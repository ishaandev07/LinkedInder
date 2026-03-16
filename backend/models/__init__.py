"""
Models package for JobTinder.
"""
from .base import Base, BaseModel, TimestampMixin
from .user import User, UserRole
from .candidate import Candidate
from .job import Job
from backend.models.match import Match

__all__ = [
    "Base",
    "BaseModel", 
    "TimestampMixin",
    "User",
    "UserRole",
    "Candidate",
    "Job",
    "Match"
]
