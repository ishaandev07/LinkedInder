"""
Schemas package for JobTinder.
"""
from backend.schemas.auth import (
    UserRole,
    UserRegister,
    UserLogin,
    Token,
    TokenData,
    UserResponse,
    UserUpdate,
    PasswordChange
)
from backend.schemas.candidate import (
    ExperienceEntry,
    EducationEntry,
    CandidateBase,
    CandidateCreate,
    CandidateUpdate,
    CandidateResponse,
    CVParseResponse,
    CandidateWithScore
)
from backend.schemas.job import (
    JobBase,
    JobCreate,
    JobUpdate,
    JobResponse,
    JobWithCandidateCount,
    JobListResponse
)
from backend.schemas.match import (
    ScoreBreakdown,
    MatchCreate,
    MatchUpdate,
    MatchResponse,
    RankedCandidateResponse,
    JobFitResponse,
    MatchListResponse
)

__all__ = [
    # Auth
    "UserRole",
    "UserRegister",
    "UserLogin",
    "Token",
    "TokenData",
    "UserResponse",
    "UserUpdate",
    "PasswordChange",
    # Candidate
    "ExperienceEntry",
    "EducationEntry",
    "CandidateBase",
    "CandidateCreate",
    "CandidateUpdate",
    "CandidateResponse",
    "CVParseResponse",
    "CandidateWithScore",
    # Job
    "JobBase",
    "JobCreate",
    "JobUpdate",
    "JobResponse",
    "JobWithCandidateCount",
    "JobListResponse",
    # Match
    "ScoreBreakdown",
    "MatchCreate",
    "MatchUpdate",
    "MatchResponse",
    "RankedCandidateResponse",
    "JobFitResponse",
    "MatchListResponse"
]
