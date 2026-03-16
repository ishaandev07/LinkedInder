"""
User model for authentication and authorization.
"""
from sqlalchemy import Column, String, Boolean, Enum
from sqlalchemy.orm import relationship
import enum

from .base import BaseModel


class UserRole(str, enum.Enum):
    CANDIDATE = "candidate"
    RECRUITER = "recruiter"
    ADMIN = "admin"


class User(BaseModel):
    """User model for authentication."""
    __tablename__ = "users"
    
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(String(20), default=UserRole.CANDIDATE.value, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    # Relationships
    candidate_profile = relationship("Candidate", back_populates="user", uselist=False)
    jobs = relationship("Job", back_populates="recruiter")
    
    def __repr__(self):
        return f"<User(id={self.id}, email={self.email}, role={self.role})>"
    
    @property
    def is_candidate(self) -> bool:
        return self.role == UserRole.CANDIDATE.value
    
    @property
    def is_recruiter(self) -> bool:
        return self.role == UserRole.RECRUITER.value
    
    @property
    def is_admin(self) -> bool:
        return self.role == UserRole.ADMIN.value
