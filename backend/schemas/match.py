"""
Pydantic schemas for matches.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime


class ScoreBreakdown(BaseModel):
    """Detailed score breakdown."""
    hard_skill_score: float = Field(default=0, description="Hard skills match score (max 40)")
    soft_skill_score: float = Field(default=0, description="Soft skills score (max 15)")
    experience_score: float = Field(default=0, description="Experience relevance score (max 20)")
    prestige_score: float = Field(default=0, description="Company prestige score (max 10)")
    seniority_score: float = Field(default=0, description="Seniority alignment score (max 10)")
    bonus_score: float = Field(default=0, description="Bonus parameters score (max 5)")
    total_score: float = Field(default=0, description="Total score (0-100)")
    
    # Detailed breakdown
    matched_hard_skills: List[str] = []
    missing_hard_skills: List[str] = []
    matched_soft_skills: List[str] = []
    experience_years_match: bool = False
    seniority_match: bool = False
    embedding_similarity: float = 0


class MatchCreate(BaseModel):
    """Schema for creating a match."""
    candidate_id: int
    job_id: int


class MatchUpdate(BaseModel):
    """Schema for updating a match."""
    status: Optional[str] = None
    is_shortlisted: Optional[bool] = None
    candidate_interested: Optional[bool] = None
    recruiter_interested: Optional[bool] = None


class MatchResponse(BaseModel):
    """Schema for match response."""
    id: int
    candidate_id: int
    job_id: int
    total_score: float
    hard_skill_score: float
    soft_skill_score: float
    experience_score: float
    prestige_score: float
    seniority_score: float
    bonus_score: float
    score_breakdown: Dict = {}
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    embedding_similarity: float = 0
    status: str = "pending"
    is_shortlisted: bool = False
    candidate_interested: Optional[bool] = None
    recruiter_interested: Optional[bool] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class RankedCandidateResponse(BaseModel):
    """Schema for ranked candidate in job matches."""
    candidate_id: int
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    candidate_location: Optional[str] = None
    seniority_level: Optional[str] = None
    experience_years: float = 0
    hard_skills: List[str] = []
    soft_skills: List[str] = []
    
    # Scores
    total_score: float
    hard_skill_score: float
    soft_skill_score: float
    experience_score: float
    prestige_score: float
    seniority_score: float
    bonus_score: float
    
    # Skills analysis
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    
    # Status
    status: str = "pending"
    is_shortlisted: bool = False
    
    rank: int = 0


class JobFitResponse(BaseModel):
    """Schema for candidate's job fit score."""
    job_id: int
    job_title: str
    company: Optional[str] = None
    location: Optional[str] = None
    
    # Scores
    total_score: float
    hard_skill_score: float
    soft_skill_score: float
    experience_score: float
    prestige_score: float
    seniority_score: float
    bonus_score: float
    
    # Skills analysis
    matched_skills: List[str] = []
    missing_skills: List[str] = []
    
    # Job details
    required_skills: List[str] = []
    min_experience_years: int = 0
    seniority_level: Optional[str] = None
    
    # Status
    status: str = "pending"
    candidate_interested: Optional[bool] = None


class MatchListResponse(BaseModel):
    """Schema for paginated match list."""
    matches: List[MatchResponse]
    total: int
    page: int
    per_page: int
