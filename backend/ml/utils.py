"""
Utility functions and data for ML modules.
"""
import re
from typing import List, Dict, Set

# Company prestige database (tier 1-4, higher is more prestigious)
COMPANY_PRESTIGE = {
    # Tier 4 - FAANG+ and Top Tech
    "google": 4, "meta": 4, "facebook": 4, "apple": 4, "amazon": 4, "netflix": 4,
    "microsoft": 4, "openai": 4, "deepmind": 4, "stripe": 4, "airbnb": 4,
    "uber": 4, "linkedin": 4, "twitter": 4, "x corp": 4, "nvidia": 4,
    "salesforce": 4, "adobe": 4, "palantir": 4, "snowflake": 4, "databricks": 4,
    
    # Tier 3 - Major Tech & Fortune 500
    "ibm": 3, "oracle": 3, "intel": 3, "cisco": 3, "vmware": 3, "sap": 3,
    "paypal": 3, "shopify": 3, "spotify": 3, "slack": 3, "zoom": 3,
    "square": 3, "block": 3, "docusign": 3, "dropbox": 3, "atlassian": 3,
    "twilio": 3, "cloudflare": 3, "mongodb": 3, "elastic": 3, "redis": 3,
    "jpmorgan": 3, "goldman sachs": 3, "morgan stanley": 3, "blackrock": 3,
    "mckinsey": 3, "bcg": 3, "bain": 3, "deloitte": 3, "accenture": 3, "pwc": 3,
    
    # Tier 2 - Established Companies
    "walmart": 2, "target": 2, "costco": 2, "homedepot": 2, "lowes": 2,
    "dell": 2, "hp": 2, "lenovo": 2, "samsung": 2, "sony": 2,
    "visa": 2, "mastercard": 2, "amex": 2, "capital one": 2, "chase": 2,
    "bank of america": 2, "wells fargo": 2, "citi": 2, "barclays": 2,
    "kpmg": 2, "ey": 2, "ernst & young": 2, "cognizant": 2, "infosys": 2,
    "tcs": 2, "wipro": 2, "capgemini": 2, "hcl": 2,
    
    # Tier 1 - Startups and Smaller Companies (default)
}

# Canonical skill mapping (variations → canonical name)
SKILL_MAPPING = {
    # Programming Languages
    "python": "Python", "py": "Python", "python3": "Python",
    "javascript": "JavaScript", "js": "JavaScript", "es6": "JavaScript",
    "typescript": "TypeScript", "ts": "TypeScript",
    "java": "Java", "j2ee": "Java", "j2se": "Java",
    "c++": "C++", "cpp": "C++", "c plus plus": "C++",
    "c#": "C#", "csharp": "C#", "c sharp": "C#", ".net": ".NET",
    "golang": "Go", "go lang": "Go", "go": "Go",
    "rust": "Rust", "ruby": "Ruby", "php": "PHP",
    "swift": "Swift", "kotlin": "Kotlin", "scala": "Scala",
    "r": "R", "matlab": "MATLAB", "julia": "Julia",
    
    # Web Frameworks
    "react": "React", "reactjs": "React", "react.js": "React",
    "angular": "Angular", "angularjs": "Angular",
    "vue": "Vue.js", "vuejs": "Vue.js", "vue.js": "Vue.js",
    "nextjs": "Next.js", "next.js": "Next.js", "next": "Next.js",
    "node": "Node.js", "nodejs": "Node.js", "node.js": "Node.js",
    "express": "Express.js", "expressjs": "Express.js",
    "django": "Django", "flask": "Flask", "fastapi": "FastAPI",
    "spring": "Spring", "springboot": "Spring Boot", "spring boot": "Spring Boot",
    "rails": "Ruby on Rails", "ruby on rails": "Ruby on Rails",
    "laravel": "Laravel", "symfony": "Symfony",
    
    # Databases
    "postgresql": "PostgreSQL", "postgres": "PostgreSQL", "psql": "PostgreSQL",
    "mysql": "MySQL", "mariadb": "MariaDB",
    "mongodb": "MongoDB", "mongo": "MongoDB",
    "redis": "Redis", "elasticsearch": "Elasticsearch", "elastic": "Elasticsearch",
    "cassandra": "Cassandra", "dynamodb": "DynamoDB", "dynamo": "DynamoDB",
    "sql server": "SQL Server", "mssql": "SQL Server",
    "oracle db": "Oracle DB", "oracle database": "Oracle DB",
    "sqlite": "SQLite", "neo4j": "Neo4j",
    
    # Cloud & DevOps
    "aws": "AWS", "amazon web services": "AWS",
    "gcp": "GCP", "google cloud": "GCP", "google cloud platform": "GCP",
    "azure": "Azure", "microsoft azure": "Azure",
    "docker": "Docker", "kubernetes": "Kubernetes", "k8s": "Kubernetes",
    "terraform": "Terraform", "ansible": "Ansible", "puppet": "Puppet",
    "jenkins": "Jenkins", "gitlab ci": "GitLab CI", "github actions": "GitHub Actions",
    "circleci": "CircleCI", "travis": "Travis CI",
    
    # Data & ML
    "machine learning": "Machine Learning", "ml": "Machine Learning",
    "deep learning": "Deep Learning", "dl": "Deep Learning",
    "artificial intelligence": "AI", "ai": "AI",
    "tensorflow": "TensorFlow", "tf": "TensorFlow",
    "pytorch": "PyTorch", "torch": "PyTorch",
    "scikit-learn": "Scikit-learn", "sklearn": "Scikit-learn",
    "pandas": "Pandas", "numpy": "NumPy", "scipy": "SciPy",
    "spark": "Apache Spark", "apache spark": "Apache Spark", "pyspark": "Apache Spark",
    "hadoop": "Hadoop", "hive": "Hive", "kafka": "Kafka",
    "nlp": "NLP", "natural language processing": "NLP",
    "computer vision": "Computer Vision", "cv": "Computer Vision",
    
    # Other Tools
    "git": "Git", "github": "GitHub", "gitlab": "GitLab", "bitbucket": "Bitbucket",
    "jira": "Jira", "confluence": "Confluence", "trello": "Trello",
    "figma": "Figma", "sketch": "Sketch", "photoshop": "Photoshop",
    "linux": "Linux", "unix": "Unix", "bash": "Bash", "shell": "Shell Scripting",
    "graphql": "GraphQL", "rest": "REST APIs", "restful": "REST APIs",
    "microservices": "Microservices", "api": "API Development",
    "agile": "Agile", "scrum": "Scrum", "kanban": "Kanban",
}

# Soft skills keywords
SOFT_SKILLS = {
    "communication", "leadership", "teamwork", "collaboration", "problem solving",
    "problem-solving", "critical thinking", "analytical", "creativity", "adaptability",
    "time management", "organization", "organizational", "interpersonal", "negotiation",
    "presentation", "public speaking", "mentoring", "coaching", "conflict resolution",
    "decision making", "decision-making", "emotional intelligence", "empathy",
    "attention to detail", "detail-oriented", "self-motivated", "proactive",
    "multitasking", "flexibility", "patience", "resilience", "work ethic",
    "initiative", "accountability", "integrity", "reliability", "dependable"
}

# Seniority level indicators
SENIORITY_INDICATORS = {
    "junior": ["junior", "entry level", "entry-level", "associate", "trainee", "intern", "graduate", "fresher"],
    "mid": ["mid", "mid-level", "intermediate", "developer", "engineer", "analyst"],
    "senior": ["senior", "sr", "lead", "principal", "staff", "expert"],
    "lead": ["lead", "tech lead", "team lead", "manager", "head of", "director"],
    "executive": ["executive", "vp", "vice president", "cto", "ceo", "cfo", "chief", "partner", "founder"]
}

# Education keywords
EDUCATION_KEYWORDS = {
    "degrees": ["bachelor", "master", "phd", "doctorate", "mba", "bs", "ba", "ms", "ma", "bsc", "msc"],
    "fields": ["computer science", "software engineering", "information technology", "data science",
               "mathematics", "statistics", "physics", "electrical engineering", "mechanical engineering",
               "business administration", "economics", "finance"]
}


def normalize_skill(skill: str) -> str:
    """Normalize a skill name to its canonical form."""
    skill_lower = skill.lower().strip()
    return SKILL_MAPPING.get(skill_lower, skill.title())


def extract_skills_from_text(text: str) -> Dict[str, List[str]]:
    """
    Extract hard and soft skills from text.
    
    Returns:
        Dictionary with 'hard_skills' and 'soft_skills' lists
    """
    text_lower = text.lower()
    
    hard_skills = set()
    soft_skills = set()
    
    # Extract hard skills
    for variation, canonical in SKILL_MAPPING.items():
        # Use word boundary matching
        pattern = r'\b' + re.escape(variation) + r'\b'
        if re.search(pattern, text_lower):
            hard_skills.add(canonical)
    
    # Extract soft skills
    for skill in SOFT_SKILLS:
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            soft_skills.add(skill.title())
    
    return {
        "hard_skills": list(hard_skills),
        "soft_skills": list(soft_skills)
    }


def calculate_company_prestige(companies: List[str]) -> float:
    """
    Calculate average company prestige score (0-10 scale).
    """
    if not companies:
        return 0.0
    
    scores = []
    for company in companies:
        company_lower = company.lower().strip()
        # Check for partial matches
        for key, score in COMPANY_PRESTIGE.items():
            if key in company_lower or company_lower in key:
                scores.append(score)
                break
        else:
            scores.append(1)  # Default tier for unknown companies
    
    avg_tier = sum(scores) / len(scores)
    # Convert tier (1-4) to score (0-10)
    return (avg_tier / 4) * 10


def determine_seniority(text: str, experience_years: float) -> str:
    """
    Determine seniority level based on text and experience.
    """
    text_lower = text.lower()
    
    # Check for explicit seniority indicators (highest priority first)
    for level in ["executive", "lead", "senior", "mid", "junior"]:
        for indicator in SENIORITY_INDICATORS[level]:
            if indicator in text_lower:
                return level
    
    # Fall back to experience-based determination
    if experience_years >= 12:
        return "executive"
    elif experience_years >= 8:
        return "lead"
    elif experience_years >= 5:
        return "senior"
    elif experience_years >= 2:
        return "mid"
    else:
        return "junior"


def calculate_skill_match_score(
    candidate_skills: List[str],
    required_skills: List[str],
    preferred_skills: List[str] = None,
    skill_weights: Dict[str, float] = None
) -> Dict:
    """
    Calculate skill matching score with detailed breakdown.
    
    Returns:
        Dictionary with score, matched_skills, missing_skills
    """
    if not required_skills:
        return {
            "score": 0,
            "matched_skills": [],
            "missing_skills": [],
            "match_percentage": 0
        }
    
    # Normalize all skills
    candidate_set = {normalize_skill(s).lower() for s in candidate_skills}
    required_set = {normalize_skill(s).lower() for s in required_skills}
    preferred_set = {normalize_skill(s).lower() for s in (preferred_skills or [])}
    
    # Calculate matches
    matched_required = candidate_set & required_set
    matched_preferred = candidate_set & preferred_set
    missing_required = required_set - candidate_set
    
    # Calculate weighted score
    weights = skill_weights or {}
    total_weight = 0
    matched_weight = 0
    
    for skill in required_skills:
        skill_lower = normalize_skill(skill).lower()
        weight = weights.get(skill, 1.0)
        total_weight += weight
        if skill_lower in candidate_set:
            matched_weight += weight
    
    # Add bonus for preferred skills (25% of their weight)
    for skill in (preferred_skills or []):
        skill_lower = normalize_skill(skill).lower()
        if skill_lower in candidate_set:
            matched_weight += weights.get(skill, 1.0) * 0.25
    
    match_percentage = (matched_weight / total_weight * 100) if total_weight > 0 else 0
    
    return {
        "score": min(match_percentage, 100),
        "matched_skills": list(matched_required | matched_preferred),
        "missing_skills": list(missing_required),
        "match_percentage": match_percentage
    }
