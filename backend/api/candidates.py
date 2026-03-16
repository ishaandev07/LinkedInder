"""
Candidates API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List

from ..db.database import get_db
from ..auth.router import get_current_user, require_role
from ..models.user import User
from ..models.candidate import Candidate
from backend.schemas.candidate import CandidateResponse, CandidateUpdate, CVParseResponse
from ..services.cv_upload import CVUploadService
from ..services.ranking import RankingService

router = APIRouter(prefix="/api/candidates", tags=["Candidates"])


@router.post("/upload-cv", response_model=CVParseResponse)
async def upload_cv(
    file: UploadFile = File(...),
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db)
):
    """
    Upload and parse a CV file.
    
    Accepts PDF, DOC, DOCX, or TXT files.
    Returns parsed CV data including extracted skills, experience, etc.
    """
    # Validate file type
    allowed_types = ["application/pdf", "application/msword", 
                     "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                     "text/plain"]
    
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid file type. Please upload a PDF, DOC, DOCX, or TXT file."
        )
    
    # Read file content
    content = await file.read()
    
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Empty file uploaded"
        )
    
    # Process CV
    cv_service = CVUploadService(db)
    
    try:
        result = cv_service.upload_and_process_cv_sync(
            content,
            file.filename,
            current_user.id
        )
        
        parsed_data = result["parsed_data"]
        return CVParseResponse(
            name=parsed_data.get("name"),
            email=parsed_data.get("email"),
            phone=parsed_data.get("phone"),
            location=parsed_data.get("location"),
            summary=parsed_data.get("summary"),
            hard_skills=parsed_data.get("hard_skills", []),
            soft_skills=parsed_data.get("soft_skills", []),
            experience_years=parsed_data.get("experience_years", 0),
            experience_details=parsed_data.get("experience_details", []),
            education=parsed_data.get("education", []),
            seniority_level=parsed_data.get("seniority_level"),
            company_prestige_score=parsed_data.get("company_prestige_score", 0),
            certifications=parsed_data.get("certifications", []),
            raw_text=parsed_data.get("raw_text", "")[:5000]  # Limit raw text
        )
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/profile", response_model=CandidateResponse)
async def get_my_profile(
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db)
):
    """Get current candidate's profile."""
    candidate = db.query(Candidate).filter(
        Candidate.user_id == current_user.id
    ).first()
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate profile not found. Please upload your CV first."
        )
    
    return CandidateResponse(
        id=candidate.id,
        user_id=candidate.user_id,
        name=candidate.name,
        email=candidate.email,
        phone=candidate.phone,
        location=candidate.location,
        summary=candidate.summary,
        hard_skills=candidate.hard_skills or [],
        soft_skills=candidate.soft_skills or [],
        experience_years=candidate.experience_years or 0,
        experience_details=candidate.experience_details or [],
        education=candidate.education or [],
        seniority_level=candidate.seniority_level,
        company_prestige_score=candidate.company_prestige_score or 0,
        certifications=candidate.certifications or [],
        created_at=candidate.created_at,
        updated_at=candidate.updated_at
    )


@router.put("/profile", response_model=CandidateResponse)
async def update_my_profile(
    update_data: CandidateUpdate,
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db)
):
    """Update current candidate's profile."""
    candidate = db.query(Candidate).filter(
        Candidate.user_id == current_user.id
    ).first()
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate profile not found"
        )
    
    # Update fields
    update_dict = update_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if hasattr(candidate, field) and value is not None:
            setattr(candidate, field, value)
    
    db.commit()
    db.refresh(candidate)
    
    return CandidateResponse(
        id=candidate.id,
        user_id=candidate.user_id,
        name=candidate.name,
        email=candidate.email,
        phone=candidate.phone,
        location=candidate.location,
        summary=candidate.summary,
        hard_skills=candidate.hard_skills or [],
        soft_skills=candidate.soft_skills or [],
        experience_years=candidate.experience_years or 0,
        experience_details=candidate.experience_details or [],
        education=candidate.education or [],
        seniority_level=candidate.seniority_level,
        company_prestige_score=candidate.company_prestige_score or 0,
        certifications=candidate.certifications or [],
        created_at=candidate.created_at,
        updated_at=candidate.updated_at
    )


@router.get("/jobs", response_model=dict)
async def get_matched_jobs(
    min_score: float = 0,
    limit: int = 50,
    offset: int = 0,
    recalculate: bool = False,
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db)
):
    """
    Get jobs matched for the current candidate, ranked by fit score.
    """
    candidate = db.query(Candidate).filter(
        Candidate.user_id == current_user.id
    ).first()
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Please upload your CV first to see job matches"
        )
    
    ranking_service = RankingService(db)
    
    try:
        jobs, total = ranking_service.get_ranked_jobs_for_candidate(
            candidate.id,
            min_score=min_score,
            limit=limit,
            offset=offset,
            recalculate=recalculate
        )
        
        return {
            "jobs": jobs,
            "total": total,
            "page": offset // limit + 1 if limit > 0 else 1,
            "per_page": limit
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/jobs/{job_id}/interest")
async def express_job_interest(
    job_id: int,
    interested: bool = True,
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db)
):
    """Express interest or disinterest in a job."""
    candidate = db.query(Candidate).filter(
        Candidate.user_id == current_user.id
    ).first()
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate profile not found"
        )
    
    from ..models.match import Match
    
    match = db.query(Match).filter(
        Match.candidate_id == candidate.id,
        Match.job_id == job_id
    ).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job match not found"
        )
    
    ranking_service = RankingService(db)
    ranking_service.express_interest(match.id, is_candidate=True, interested=interested)
    
    return {"message": "Interest updated successfully", "interested": interested}


@router.delete("/cv")
async def delete_cv(
    current_user: User = Depends(require_role("candidate")),
    db: Session = Depends(get_db)
):
    """Delete current candidate's CV."""
    cv_service = CVUploadService(db)
    
    if cv_service.delete_cv(current_user.id):
        return {"message": "CV deleted successfully"}
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No CV found to delete"
        )


@router.get("/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: int,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """
    Get a candidate's profile by ID (recruiter/admin only).
    """
    candidate = db.query(Candidate).filter(Candidate.id == candidate_id).first()
    
    if not candidate:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Candidate not found"
        )
    
    return CandidateResponse(
        id=candidate.id,
        user_id=candidate.user_id,
        name=candidate.name,
        email=candidate.email,
        phone=candidate.phone,
        location=candidate.location,
        summary=candidate.summary,
        hard_skills=candidate.hard_skills or [],
        soft_skills=candidate.soft_skills or [],
        experience_years=candidate.experience_years or 0,
        experience_details=candidate.experience_details or [],
        education=candidate.education or [],
        seniority_level=candidate.seniority_level,
        company_prestige_score=candidate.company_prestige_score or 0,
        certifications=candidate.certifications or [],
        created_at=candidate.created_at,
        updated_at=candidate.updated_at
    )
