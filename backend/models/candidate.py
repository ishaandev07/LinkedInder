"""
Candidate model for job seekers.
"""
from sqlalchemy import Column, String, Integer, Float, ForeignKey, Text, JSON, LargeBinary
from sqlalchemy.orm import relationship

from .base import BaseModel


class Candidate(BaseModel):
    """Candidate profile with parsed CV data."""
    __tablename__ = "candidates"
    
    user_id = Column(Integer, ForeignKey("users.id"), unique=True, nullable=False)
    
    # Parsed CV Data
    cv_file_path = Column(String(500), nullable=True)
    cv_text = Column(Text, nullable=True)
    
    # Extracted Information
    name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    phone = Column(String(50), nullable=True)
    location = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)
    
    # Skills (stored as JSON arrays)
    hard_skills = Column(JSON, default=list)
    soft_skills = Column(JSON, default=list)
    
    # Experience
    experience_years = Column(Float, default=0)
    experience_details = Column(JSON, default=list)  # List of job experiences
    
    # Education
    education = Column(JSON, default=list)  # List of education entries
    
    # Seniority & Prestige
    seniority_level = Column(String(50), nullable=True)  # junior, mid, senior, lead, executive
    company_prestige_score = Column(Float, default=0)  # 0-10 scale
    
    # Certifications
    certifications = Column(JSON, default=list)
    
    # Embedding for vector search
    embedding = Column(LargeBinary, nullable=True)
    embedding_text = Column(Text, nullable=True)  # Text used to generate embedding
    
    # Relationships
    user = relationship("User", back_populates="candidate_profile")
    matches = relationship("Match", back_populates="candidate")
    
    def __repr__(self):
        return f"<Candidate(id={self.id}, name={self.name}, seniority={self.seniority_level})>"
    
    def to_dict(self) -> dict:
        """Convert candidate to dictionary for API responses."""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "name": self.name,
            "email": self.email,
            "phone": self.phone,
            "location": self.location,
            "summary": self.summary,
            "hard_skills": self.hard_skills or [],
            "soft_skills": self.soft_skills or [],
            "experience_years": self.experience_years,
            "experience_details": self.experience_details or [],
            "education": self.education or [],
            "seniority_level": self.seniority_level,
            "company_prestige_score": self.company_prestige_score,
            "certifications": self.certifications or [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
