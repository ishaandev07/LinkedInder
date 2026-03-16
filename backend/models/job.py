"""
Job posting model for recruiters.
"""
from sqlalchemy import Column, String, Integer, Float, ForeignKey, Text, JSON, Boolean, LargeBinary
from sqlalchemy.orm import relationship

from .base import BaseModel


class Job(BaseModel):
    """Job posting model."""
    __tablename__ = "jobs"
    
    recruiter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Job Details
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    location = Column(String(255), nullable=True)
    
    # Skills Requirements (JSON arrays)
    required_skills = Column(JSON, default=list)  # Must-have skills
    preferred_skills = Column(JSON, default=list)  # Nice-to-have skills
    skill_weights = Column(JSON, default=dict)  # Custom weights per skill
    
    # Experience Requirements
    min_experience_years = Column(Integer, default=0)
    max_experience_years = Column(Integer, nullable=True)
    
    # Seniority
    seniority_level = Column(String(50), nullable=True)  # junior, mid, senior, lead, executive
    
    # Compensation
    salary_min = Column(Integer, nullable=True)
    salary_max = Column(Integer, nullable=True)
    salary_currency = Column(String(10), default="USD")
    
    # Status
    is_active = Column(Boolean, default=True)
    
    # Embedding for vector search
    embedding = Column(LargeBinary, nullable=True)
    embedding_text = Column(Text, nullable=True)
    
    # Relationships
    recruiter = relationship("User", back_populates="jobs")
    matches = relationship("Match", back_populates="job")
    
    def __repr__(self):
        return f"<Job(id={self.id}, title={self.title})>"
    
    def to_dict(self) -> dict:
        """Convert job to dictionary for API responses."""
        return {
            "id": self.id,
            "recruiter_id": self.recruiter_id,
            "title": self.title,
            "description": self.description,
            "location": self.location,
            "required_skills": self.required_skills or [],
            "preferred_skills": self.preferred_skills or [],
            "skill_weights": self.skill_weights or {},
            "min_experience_years": self.min_experience_years,
            "max_experience_years": self.max_experience_years,
            "seniority_level": self.seniority_level,
            "salary_min": self.salary_min,
            "salary_max": self.salary_max,
            "salary_currency": self.salary_currency,
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
