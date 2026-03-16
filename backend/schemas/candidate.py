"""
Pydantic schemas for candidates.
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ExperienceEntry(BaseModel):
    """Schema for work experience entry."""
    company: str
    title: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    duration_months: Optional[int] = None
    description: Optional[str] = None
    is_current: bool = False


class EducationEntry(BaseModel):
    """Schema for education entry."""
    institution: str
    degree: Optional[str] = None
    field_of_study: Optional[str] = None
    graduation_year: Optional[int] = None


class CandidateBase(BaseModel):
    """Base schema for candidate data."""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None


class CandidateCreate(CandidateBase):
    """Schema for creating a candidate profile."""
    hard_skills: List[str] = Field(default_factory=list)
    soft_skills: List[str] = Field(default_factory=list)
    experience_years: float = 0
    experience_details: List[ExperienceEntry] = Field(default_factory=list)
    education: List[EducationEntry] = Field(default_factory=list)
    seniority_level: Optional[str] = None
    certifications: List[str] = Field(default_factory=list)


class CandidateUpdate(BaseModel):
    """Schema for updating candidate profile."""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    hard_skills: Optional[List[str]] = None
    soft_skills: Optional[List[str]] = None
    seniority_level: Optional[str] = None


class CandidateResponse(CandidateBase):
    """Schema for candidate response."""
    id: int
    user_id: int
    hard_skills: List[str] = []
    soft_skills: List[str] = []
    experience_years: float = 0
    experience_details: List[dict] = []
    education: List[dict] = []
    seniority_level: Optional[str] = None
    company_prestige_score: float = 0
    certifications: List[str] = []
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CVParseResponse(BaseModel):
    """Schema for parsed CV response."""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    hard_skills: List[str] = []
    soft_skills: List[str] = []
    experience_years: float = 0
    experience_details: List[dict] = []
    education: List[dict] = []
    seniority_level: Optional[str] = None
    company_prestige_score: float = 0
    certifications: List[str] = []
    raw_text: Optional[str] = None


class CandidateWithScore(CandidateResponse):
    """Schema for candidate with match score."""
    match_score: float = 0
    hard_skill_score: float = 0
    soft_skill_score: float = 0
    experience_score: float = 0
    prestige_score: float = 0
    seniority_score: float = 0
    bonus_score: float = 0
    matched_skills: List[str] = []
    missing_skills: List[str] = []
