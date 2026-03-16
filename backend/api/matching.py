"""
Matching API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..db.database import get_db
from ..auth.router import get_current_user, require_role
from ..models.user import User
from ..models.match import Match
from ..models.candidate import Candidate
from ..models.job import Job
from backend.schemas.match import MatchResponse, MatchUpdate, RankedCandidateResponse, JobFitResponse
from ..services.ranking import RankingService
from ..services.scoring import ScoringService

router = APIRouter(prefix="/api/matches", tags=["Matches"])


@router.get("", response_model=dict)
async def list_matches(
    status_filter: Optional[str] = None,
    is_shortlisted: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List matches for the current user.
    
    Candidates see their job matches.
    Recruiters see candidate matches for their jobs.
    """
    query = db.query(Match)
    
    if current_user.role == "candidate":
        # Get candidate's matches
        candidate = db.query(Candidate).filter(
            Candidate.user_id == current_user.id
        ).first()
        
        if not candidate:
            return {"matches": [], "total": 0}
        
        query = query.filter(Match.candidate_id == candidate.id)
    
    elif current_user.role == "recruiter":
        # Get matches for recruiter's jobs
        job_ids = [job.id for job in db.query(Job).filter(
            Job.recruiter_id == current_user.id
        ).all()]
        
        query = query.filter(Match.job_id.in_(job_ids))
    
    # Apply filters
    if status_filter:
        query = query.filter(Match.status == status_filter)
    
    if is_shortlisted is not None:
        query = query.filter(Match.is_shortlisted == is_shortlisted)
    
    # Get total and apply pagination
    total = query.count()
    matches = query.order_by(Match.total_score.desc()).offset(offset).limit(limit).all()
    
    return {
        "matches": [match.to_dict() for match in matches],
        "total": total,
        "page": offset // limit + 1 if limit > 0 else 1,
        "per_page": limit
    }


@router.get("/{match_id}", response_model=MatchResponse)
async def get_match(
    match_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific match by ID."""
    match = db.query(Match).filter(Match.id == match_id).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Verify access
    if current_user.role == "candidate":
        candidate = db.query(Candidate).filter(
            Candidate.user_id == current_user.id
        ).first()
        if not candidate or match.candidate_id != candidate.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this match"
            )
    
    elif current_user.role == "recruiter":
        job = db.query(Job).filter(Job.id == match.job_id).first()
        if not job or job.recruiter_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to view this match"
            )
    
    return MatchResponse(**match.to_dict())


@router.put("/{match_id}", response_model=MatchResponse)
async def update_match(
    match_id: int,
    update_data: MatchUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a match (status, shortlist, interest)."""
    match = db.query(Match).filter(Match.id == match_id).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    ranking_service = RankingService(db)
    
    # Handle based on user role
    if current_user.role == "candidate":
        candidate = db.query(Candidate).filter(
            Candidate.user_id == current_user.id
        ).first()
        
        if not candidate or match.candidate_id != candidate.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized"
            )
        
        # Candidates can only update their interest
        if update_data.candidate_interested is not None:
            ranking_service.express_interest(
                match_id,
                is_candidate=True,
                interested=update_data.candidate_interested
            )
    
    elif current_user.role in ["recruiter", "admin"]:
        job = db.query(Job).filter(Job.id == match.job_id).first()
        
        if current_user.role == "recruiter" and (not job or job.recruiter_id != current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized"
            )
        
        # Recruiters can update status, shortlist, and their interest
        if update_data.status:
            ranking_service.update_match_status(match_id, update_data.status)
        
        if update_data.is_shortlisted is not None:
            ranking_service.shortlist_candidate(match_id, update_data.is_shortlisted)
        
        if update_data.recruiter_interested is not None:
            ranking_service.express_interest(
                match_id,
                is_candidate=False,
                interested=update_data.recruiter_interested
            )
    
    db.refresh(match)
    return MatchResponse(**match.to_dict())


@router.post("/{match_id}/shortlist")
async def shortlist_candidate(
    match_id: int,
    shortlist: bool = True,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """Shortlist or unshortlist a candidate for a job."""
    match = db.query(Match).filter(Match.id == match_id).first()
    
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Match not found"
        )
    
    # Verify ownership
    job = db.query(Job).filter(Job.id == match.job_id).first()
    if current_user.role == "recruiter" and job.recruiter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    ranking_service = RankingService(db)
    ranking_service.shortlist_candidate(match_id, shortlist)
    
    return {
        "message": f"Candidate {'shortlisted' if shortlist else 'removed from shortlist'}",
        "match_id": match_id,
        "is_shortlisted": shortlist
    }


@router.post("/calculate")
async def calculate_match(
    candidate_id: int,
    job_id: int,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """Calculate match score between a specific candidate and job."""
    scoring_service = ScoringService(db)
    
    try:
        match = scoring_service.create_or_update_match(candidate_id, job_id)
        return match.to_dict()
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/search/by-skills")
async def search_by_skills(
    skills: str,  # Comma-separated skills
    min_match_percentage: float = 50,
    limit: int = 50,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """
    Search candidates by skills.
    
    Pass skills as comma-separated string (e.g., "Python,FastAPI,PostgreSQL")
    """
    skill_list = [s.strip() for s in skills.split(",") if s.strip()]
    
    if not skill_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please provide at least one skill"
        )
    
    ranking_service = RankingService(db)
    results = ranking_service.search_candidates_by_skills(
        skill_list,
        min_match_percentage=min_match_percentage,
        limit=limit
    )
    
    return {
        "candidates": results,
        "search_skills": skill_list,
        "total": len(results)
    }


@router.get("/shortlisted/{job_id}")
async def get_shortlisted_candidates(
    job_id: int,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """Get all shortlisted candidates for a job."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    if current_user.role == "recruiter" and job.recruiter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    matches = db.query(Match, Candidate).join(
        Candidate, Match.candidate_id == Candidate.id
    ).filter(
        Match.job_id == job_id,
        Match.is_shortlisted == True
    ).order_by(Match.total_score.desc()).all()
    
    return {
        "job_id": job_id,
        "job_title": job.title,
        "shortlisted": [
            {
                "match": match.to_dict(),
                "candidate": candidate.to_dict()
            }
            for match, candidate in matches
        ],
        "total": len(matches)
    }
