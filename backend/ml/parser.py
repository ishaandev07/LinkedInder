"""
CV/Resume parser using spaCy and regex-based extraction.
"""
import re
import spacy
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging

try:
    import pdfplumber
except ImportError:
    pdfplumber = None

try:
    from PyPDF2 import PdfReader
except ImportError:
    PdfReader = None

from backend.ml.utils import (
    extract_skills_from_text,
    calculate_company_prestige,
    determine_seniority,
    COMPANY_PRESTIGE,
    EDUCATION_KEYWORDS
)

logger = logging.getLogger(__name__)


class CVParser:
    """Parser for extracting structured information from CVs/resumes."""
    
    def __init__(self, model_name: str = "en_core_web_sm"):
        """
        Initialize the CV parser.
        
        Args:
            model_name: spaCy model to use for NLP
        """
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            logger.warning(f"Model {model_name} not found. Downloading...")
            from spacy.cli import download
            download(model_name)
            self.nlp = spacy.load(model_name)
        
        # Regex patterns
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_pattern = re.compile(r'[\+]?[(]?[0-9]{1,3}[)]?[-\s\.]?[(]?[0-9]{1,4}[)]?[-\s\.]?[0-9]{1,4}[-\s\.]?[0-9]{1,9}')
        self.year_pattern = re.compile(r'\b(19|20)\d{2}\b')
        self.date_range_pattern = re.compile(r'((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4})\s*[-–—to]+\s*((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s*\d{4}|[Pp]resent|[Cc]urrent)', re.IGNORECASE)
        self.year_range_pattern = re.compile(r'\b(19|20)(\d{2})\s*[-–—to]+\s*((19|20)(\d{2})|[Pp]resent|[Cc]urrent)\b')
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """
        Extract text from a PDF file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text content
        """
        text = ""
        
        # Try pdfplumber first (better text extraction)
        if pdfplumber:
            try:
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                if text.strip():
                    return text
            except Exception as e:
                logger.warning(f"pdfplumber extraction failed: {e}")
        
        # Fallback to PyPDF2
        if PdfReader:
            try:
                reader = PdfReader(pdf_path)
                for page in reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            except Exception as e:
                logger.error(f"PyPDF2 extraction failed: {e}")
        
        return text
    
    def extract_name(self, text: str, doc: spacy.tokens.Doc) -> Optional[str]:
        """Extract candidate name from CV."""
        # Try to find PERSON entities at the beginning of the document
        first_500_chars = text[:500]
        first_doc = self.nlp(first_500_chars)
        
        for ent in first_doc.ents:
            if ent.label_ == "PERSON":
                name = ent.text.strip()
                # Validate it looks like a name (2-4 words, each capitalized)
                words = name.split()
                if 1 <= len(words) <= 4 and all(w[0].isupper() for w in words if w):
                    return name
        
        # Fallback: look for name patterns at the start
        lines = text.strip().split('\n')
        for line in lines[:5]:
            line = line.strip()
            # Skip lines that are clearly not names
            if '@' in line or len(line) > 50 or len(line) < 3:
                continue
            # Check if it looks like a name
            words = line.split()
            if 2 <= len(words) <= 4 and all(w[0].isupper() for w in words if w and w[0].isalpha()):
                return line
        
        return None
    
    def extract_email(self, text: str) -> Optional[str]:
        """Extract email address from CV."""
        matches = self.email_pattern.findall(text)
        return matches[0] if matches else None
    
    def extract_phone(self, text: str) -> Optional[str]:
        """Extract phone number from CV."""
        matches = self.phone_pattern.findall(text)
        if matches:
            # Clean up the phone number
            phone = matches[0]
            phone = re.sub(r'[^\d+]', '', phone)
            if len(phone) >= 10:
                return phone
        return None
    
    def extract_location(self, text: str, doc: spacy.tokens.Doc) -> Optional[str]:
        """Extract location from CV."""
        # Look for GPE (Geo-Political Entity) and LOC entities
        locations = []
        for ent in doc.ents:
            if ent.label_ in ["GPE", "LOC"]:
                locations.append(ent.text)
        
        if locations:
            # Return the most common or first location
            return locations[0]
        
        # Fallback: look for common location patterns
        location_patterns = [
            r'(?:Location|Address|Based in|Located in)[:\s]+([A-Za-z\s,]+)',
            r'([A-Z][a-z]+(?:\s[A-Z][a-z]+)*,\s*[A-Z]{2})',  # City, ST format
        ]
        
        for pattern in location_patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1).strip()
        
        return None
    
    def extract_experience(self, text: str) -> Tuple[float, List[Dict]]:
        """
        Extract work experience details.
        
        Returns:
            Tuple of (total_years, list of experience entries)
        """
        experiences = []
        total_months = 0
        
        # Find date ranges
        date_ranges = self.date_range_pattern.findall(text)
        year_ranges = self.year_range_pattern.findall(text)
        
        # Process date ranges
        for start_date, end_date in date_ranges:
            try:
                start_year = int(re.search(r'\d{4}', start_date).group())
                if 'present' in end_date.lower() or 'current' in end_date.lower():
                    end_year = datetime.now().year
                    end_month = datetime.now().month
                else:
                    end_year = int(re.search(r'\d{4}', end_date).group())
                    end_month = 12
                
                # Parse start month
                month_match = re.search(r'(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)', start_date, re.I)
                if month_match:
                    month_map = {'jan': 1, 'feb': 2, 'mar': 3, 'apr': 4, 'may': 5, 'jun': 6,
                                'jul': 7, 'aug': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dec': 12}
                    start_month = month_map.get(month_match.group().lower()[:3], 1)
                else:
                    start_month = 1
                
                months = (end_year - start_year) * 12 + (end_month - start_month)
                if months > 0:
                    total_months += months
                    experiences.append({
                        "start_date": start_date,
                        "end_date": end_date,
                        "duration_months": months,
                        "is_current": 'present' in end_date.lower() or 'current' in end_date.lower()
                    })
            except (ValueError, AttributeError):
                continue
        
        # Process year ranges
        for match in year_ranges:
            try:
                start_year = int(match[0] + match[1])
                if match[2].lower() in ['present', 'current']:
                    end_year = datetime.now().year
                else:
                    end_year = int(match[3] + match[4])
                
                years = end_year - start_year
                if years > 0 and years < 50:  # Sanity check
                    months = years * 12
                    # Avoid double counting if we already have this range
                    if not any(e.get('duration_months') == months for e in experiences):
                        total_months += months
                        experiences.append({
                            "start_date": str(start_year),
                            "end_date": str(end_year) if end_year != datetime.now().year else "Present",
                            "duration_months": months,
                            "is_current": end_year == datetime.now().year
                        })
            except (ValueError, IndexError):
                continue
        
        # Extract company names and job titles from experience sections
        experience_section_pattern = re.compile(
            r'(?:experience|employment|work history|professional experience)[\s\S]*?(?=(?:education|skills|projects|certifications|$))',
            re.IGNORECASE
        )
        
        exp_section = experience_section_pattern.search(text)
        if exp_section:
            exp_text = exp_section.group()
            doc = self.nlp(exp_text)
            
            companies = []
            for ent in doc.ents:
                if ent.label_ == "ORG":
                    company = ent.text.strip()
                    # Filter out common false positives
                    if len(company) > 2 and company.lower() not in ['university', 'college', 'school']:
                        companies.append(company)
            
            # Add company information to experiences
            for i, exp in enumerate(experiences):
                if i < len(companies):
                    exp['company'] = companies[i]
        
        total_years = total_months / 12 if total_months > 0 else 0
        
        # If no experience found, estimate from years mentioned
        if total_years == 0:
            years_mentioned = self.year_pattern.findall(text)
            if years_mentioned:
                years = [int(y) for y in years_mentioned if 1990 <= int(y) <= datetime.now().year]
                if len(years) >= 2:
                    total_years = max(years) - min(years)
        
        return round(total_years, 1), experiences
    
    def extract_education(self, text: str) -> List[Dict]:
        """Extract education information."""
        education = []
        
        # Find education section
        edu_section_pattern = re.compile(
            r'(?:education|academic|qualification)[\s\S]*?(?=(?:experience|skills|projects|$))',
            re.IGNORECASE
        )
        
        edu_section = edu_section_pattern.search(text)
        if edu_section:
            edu_text = edu_section.group()
        else:
            edu_text = text
        
        doc = self.nlp(edu_text)
        
        # Find institutions (ORG entities)
        institutions = []
        for ent in doc.ents:
            if ent.label_ == "ORG":
                inst = ent.text.strip()
                if any(keyword in inst.lower() for keyword in ['university', 'college', 'institute', 'school']):
                    institutions.append(inst)
        
        # Find degrees
        for degree_keyword in EDUCATION_KEYWORDS["degrees"]:
            pattern = rf'\b{degree_keyword}[\'s]*\s*(?:of|in)?\s*([A-Za-z\s]+)?'
            matches = re.findall(pattern, edu_text, re.IGNORECASE)
            for match in matches:
                entry = {
                    "degree": degree_keyword.upper(),
                    "field_of_study": match.strip() if match else None
                }
                if institutions:
                    entry["institution"] = institutions[0]
                education.append(entry)
        
        # Find graduation years
        years = self.year_pattern.findall(edu_text)
        if years and education:
            education[0]["graduation_year"] = int(max(years))
        
        return education
    
    def extract_certifications(self, text: str) -> List[str]:
        """Extract certifications from CV."""
        certifications = []
        
        cert_patterns = [
            r'(?:certified|certification|certificate)[:\s]+([A-Za-z0-9\s\-]+)',
            r'(AWS\s+(?:Solutions?\s+)?(?:Architect|Developer|SysOps|DevOps)[A-Za-z\s\-]*)',
            r'(Google\s+Cloud\s+[A-Za-z\s\-]+)',
            r'(Azure\s+[A-Za-z\s\-]+)',
            r'(PMP|SCRUM|CSM|CISSP|CISA|CPA|CFA|CCNA|CCNP)',
            r'(Kubernetes\s+[A-Za-z\s\-]+)',
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            certifications.extend([m.strip() for m in matches if m.strip()])
        
        return list(set(certifications))
    
    def extract_summary(self, text: str) -> Optional[str]:
        """Extract professional summary or objective."""
        summary_patterns = [
            r'(?:summary|objective|profile|about)[:\s]*\n([^\n]+(?:\n[^\n]+){0,3})',
            r'^([A-Z][^.]+(?:\.[^.]+){0,2}\.)',  # First few sentences
        ]
        
        for pattern in summary_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                summary = match.group(1).strip()
                if 50 < len(summary) < 1000:
                    return summary
        
        return None
    
    def parse(self, text: str) -> Dict:
        """
        Parse CV text and extract all information.
        
        Args:
            text: Raw CV text content
            
        Returns:
            Dictionary with all extracted information
        """
        # Process with spaCy
        doc = self.nlp(text[:100000])  # Limit text length for performance
        
        # Extract basic info
        name = self.extract_name(text, doc)
        email = self.extract_email(text)
        phone = self.extract_phone(text)
        location = self.extract_location(text, doc)
        summary = self.extract_summary(text)
        
        # Extract skills
        skills = extract_skills_from_text(text)
        hard_skills = skills["hard_skills"]
        soft_skills = skills["soft_skills"]
        
        # Extract experience
        experience_years, experience_details = self.extract_experience(text)
        
        # Extract education
        education = self.extract_education(text)
        
        # Extract certifications
        certifications = self.extract_certifications(text)
        
        # Calculate company prestige
        companies = [exp.get("company", "") for exp in experience_details if exp.get("company")]
        company_prestige_score = calculate_company_prestige(companies)
        
        # Determine seniority
        seniority_level = determine_seniority(text, experience_years)
        
        return {
            "name": name,
            "email": email,
            "phone": phone,
            "location": location,
            "summary": summary,
            "hard_skills": hard_skills,
            "soft_skills": soft_skills,
            "experience_years": experience_years,
            "experience_details": experience_details,
            "education": education,
            "certifications": certifications,
            "seniority_level": seniority_level,
            "company_prestige_score": company_prestige_score,
            "raw_text": text
        }
    
    def parse_pdf(self, pdf_path: str) -> Dict:
        """
        Parse a PDF CV file.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with all extracted information
        """
        text = self.extract_text_from_pdf(pdf_path)
        if not text.strip():
            raise ValueError("Could not extract text from PDF")
        return self.parse(text)


# Singleton instance
_parser = None


def get_parser() -> CVParser:
    """Get or create the CV parser singleton."""
    global _parser
    if _parser is None:
        _parser = CVParser()
    return _parser
