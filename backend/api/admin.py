"""
Admin API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional

from ..db.database import get_db
from ..auth.router import require_role
from ..models.user import User
from ..models.candidate import Candidate
from ..models.job import Job
from ..models.match import Match
from ..services.scoring import ScoringService
from ..services.ranking import RankingService

router = APIRouter(prefix="/api/admin", tags=["Admin"])


@router.get("/stats")
async def get_stats(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """Get platform statistics."""
    total_users = db.query(User).count()
    total_candidates = db.query(Candidate).count()
    candidates_with_cv = db.query(Candidate).filter(
        Candidate.cv_file_path.isnot(None)
    ).count()
    total_jobs = db.query(Job).count()
    active_jobs = db.query(Job).filter(Job.is_active == True).count()
    total_matches = db.query(Match).count()
    shortlisted = db.query(Match).filter(Match.is_shortlisted == True).count()
    
    # Average scores
    avg_score = db.query(func.avg(Match.total_score)).scalar() or 0
    
    # Users by role
    users_by_role = db.query(
        User.role, func.count(User.id)
    ).group_by(User.role).all()
    
    return {
        "users": {
            "total": total_users,
            "by_role": dict(users_by_role)
        },
        "candidates": {
            "total": total_candidates,
            "with_cv": candidates_with_cv
        },
        "jobs": {
            "total": total_jobs,
            "active": active_jobs
        },
        "matches": {
            "total": total_matches,
            "shortlisted": shortlisted,
            "average_score": round(avg_score, 2)
        }
    }


@router.get("/users")
async def list_users(
    role: Optional[str] = None,
    is_active: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db) 
):
    """List all users with optional filters."""
    query = db.query(User)
    
    if role:
        query = query.filter(User.role == role)
    
    if is_active is not None:
        query = query.filter(User.is_active == is_active)
    
    total = query.count()
    users = query.offset(offset).limit(limit).all()
    
    return {
        "users": [
            {
                "id": u.id,
                "email": u.email,
                "full_name": u.full_name,
                "role": u.role,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat() if u.created_at else None
            }
            for u in users
        ],
        "total": total,
        "page": offset // limit + 1 if limit > 0 else 1,
        "per_page": limit
    }


@router.put("/users/{user_id}/status")
async def update_user_status(
    user_id: int,
    is_active: bool,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """Activate or deactivate a user."""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot change your own status"
        )
    
    user.is_active = is_active
    db.commit()
    
    return {
        "message": f"User {'activated' if is_active else 'deactivated'}",
        "user_id": user_id,
        "is_active": is_active
    }


@router.put("/users/{user_id}/role")
async def update_user_role(
    user_id: int,
    role: str,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """Change a user's role."""
    valid_roles = ["candidate", "recruiter", "admin"]
    if role not in valid_roles:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid role. Must be one of: {valid_roles}"
        )
    
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    user.role = role
    db.commit()
    
    return {
        "message": f"User role updated to {role}",
        "user_id": user_id,
        "role": role
    }


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """Delete a user and their associated data."""
    user = db.query(User).filter(User.id == user_id).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    if user.id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )
    
    # Delete associated data
    if user.role == "candidate":
        candidate = db.query(Candidate).filter(Candidate.user_id == user_id).first()
        if candidate:
            db.query(Match).filter(Match.candidate_id == candidate.id).delete()
            db.delete(candidate)
    
    elif user.role == "recruiter":
        jobs = db.query(Job).filter(Job.recruiter_id == user_id).all()
        for job in jobs:
            db.query(Match).filter(Match.job_id == job.id).delete()
            db.delete(job)
    
    db.delete(user)
    db.commit()
    
    return {"message": "User deleted successfully", "user_id": user_id}


@router.post("/recalculate-all-matches")
async def recalculate_all_matches(
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """Recalculate all match scores (admin maintenance function)."""
    scoring_service = ScoringService(db)
    updated = scoring_service.recalculate_all_matches()
    
    return {
        "message": f"Recalculated {updated} matches",
        "updated_count": updated
    }


@router.get("/jobs")
async def list_all_jobs(
    is_active: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """List all jobs (admin view)."""
    query = db.query(Job)
    
    if is_active is not None:
        query = query.filter(Job.is_active == is_active)
    
    total = query.count()
    jobs = query.order_by(Job.created_at.desc()).offset(offset).limit(limit).all()
    
    return {
        "jobs": [job.to_dict() for job in jobs],
        "total": total,
        "page": offset // limit + 1 if limit > 0 else 1,
        "per_page": limit
    }


@router.get("/candidates")
async def list_all_candidates(
    has_cv: Optional[bool] = None,
    limit: int = 50,
    offset: int = 0,
    current_user: User = Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    """List all candidates (admin view)."""
    query = db.query(Candidate)
    
    if has_cv is not None:
        if has_cv:
            query = query.filter(Candidate.cv_file_path.isnot(None))
        else:
            query = query.filter(Candidate.cv_file_path.is_(None))
    
    total = query.count()
    candidates = query.offset(offset).limit(limit).all()
    
    return {
        "candidates": [c.to_dict() for c in candidates],
        "total": total,
        "page": offset // limit + 1 if limit > 0 else 1,
        "per_page": limit
    }
