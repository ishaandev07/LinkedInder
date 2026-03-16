"""
Pydantic schemas for jobs.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class JobBase(BaseModel):
    """Base schema for job data."""
    title: str = Field(..., min_length=3, max_length=255)
    description: str = Field(..., min_length=10)
    location: Optional[str] = None


class JobCreate(JobBase):
    """Schema for creating a job posting."""
    required_skills: List[str] = Field(default_factory=list)
    preferred_skills: List[str] = Field(default_factory=list)
    skill_weights: Dict[str, float] = Field(default_factory=dict)
    min_experience_years: int = Field(default=0, ge=0)
    max_experience_years: Optional[int] = Field(default=None, ge=0)
    seniority_level: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: str = "USD"
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Senior Software Engineer",
                "description": "We are looking for an experienced engineer to join our team...",
                "location": "Remote",
                "required_skills": ["Python", "FastAPI", "PostgreSQL"],
                "preferred_skills": ["Docker", "Kubernetes", "AWS"],
                "skill_weights": {"Python": 1.5, "FastAPI": 1.2},
                "min_experience_years": 5,
                "max_experience_years": 10,
                "seniority_level": "senior",
                "salary_min": 120000,
                "salary_max": 160000,
                "salary_currency": "USD"
            }
        }


class JobUpdate(BaseModel):
    """Schema for updating a job posting."""
    title: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    required_skills: Optional[List[str]] = None
    preferred_skills: Optional[List[str]] = None
    skill_weights: Optional[Dict[str, float]] = None
    min_experience_years: Optional[int] = None
    max_experience_years: Optional[int] = None
    seniority_level: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    is_active: Optional[bool] = None


class JobResponse(JobBase):
    """Schema for job response."""
    id: int
    recruiter_id: int
    required_skills: List[str] = []
    preferred_skills: List[str] = []
    skill_weights: Dict[str, float] = {}
    min_experience_years: int = 0
    max_experience_years: Optional[int] = None
    seniority_level: Optional[str] = None
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    salary_currency: str = "USD"
    is_active: bool = True
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class JobWithCandidateCount(JobResponse):
    """Schema for job with candidate match count."""
    total_candidates: int = 0
    shortlisted_count: int = 0


class JobListResponse(BaseModel):
    """Schema for paginated job list."""
    jobs: List[JobResponse]
    total: int
    page: int
    per_page: int
