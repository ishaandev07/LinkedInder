"""
Match model for candidate-job matches.
"""
from sqlalchemy import Column, Integer, Float, ForeignKey, JSON, String, Boolean
from sqlalchemy.orm import relationship

from .base import BaseModel


class Match(BaseModel):
    """Match between a candidate and a job with scoring breakdown."""
    __tablename__ = "matches"
    
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    
    # Overall Score (0-100)
    total_score = Column(Float, nullable=False, default=0)
    
    # Score Breakdown
    hard_skill_score = Column(Float, default=0)  # Max 40 points
    soft_skill_score = Column(Float, default=0)  # Max 15 points
    experience_score = Column(Float, default=0)  # Max 20 points
    prestige_score = Column(Float, default=0)    # Max 10 points
    seniority_score = Column(Float, default=0)   # Max 10 points
    bonus_score = Column(Float, default=0)       # Max 5 points
    
    # Detailed Breakdown (JSON)
    score_breakdown = Column(JSON, default=dict)
    
    # Matched and Missing Skills
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    
    # Vector similarity score (cosine similarity)
    embedding_similarity = Column(Float, default=0)
    
    # Status
    status = Column(String(20), default="pending")  # pending, viewed, shortlisted, rejected, hired
    
    # Flags
    is_shortlisted = Column(Boolean, default=False)
    candidate_interested = Column(Boolean, nullable=True)  # True=interested, False=not interested, None=not responded
    recruiter_interested = Column(Boolean, nullable=True)
    
    # Relationships
    candidate = relationship("Candidate", back_populates="matches")
    job = relationship("Job", back_populates="matches")
    
    def __repr__(self):
        return f"<Match(candidate_id={self.candidate_id}, job_id={self.job_id}, score={self.total_score})>"
    
    def to_dict(self) -> dict:
        """Convert match to dictionary for API responses."""
        return {
            "id": self.id,
            "candidate_id": self.candidate_id,
            "job_id": self.job_id,
            "total_score": round(self.total_score, 2),
            "hard_skill_score": round(self.hard_skill_score, 2),
            "soft_skill_score": round(self.soft_skill_score, 2),
            "experience_score": round(self.experience_score, 2),
            "prestige_score": round(self.prestige_score, 2),
            "seniority_score": round(self.seniority_score, 2),
            "bonus_score": round(self.bonus_score, 2),
            "score_breakdown": self.score_breakdown or {},
            "matched_skills": self.matched_skills or [],
            "missing_skills": self.missing_skills or [],
            "embedding_similarity": round(self.embedding_similarity, 4) if self.embedding_similarity else 0,
            "status": self.status,
            "is_shortlisted": self.is_shortlisted,
            "candidate_interested": self.candidate_interested,
            "recruiter_interested": self.recruiter_interested,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None
        }
