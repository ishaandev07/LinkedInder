"""
Jobs API routes.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from ..db.database import get_db
from ..auth.router import get_current_user, require_role
from ..models.user import User
from ..models.job import Job
from backend.schemas.job import JobCreate, JobUpdate, JobResponse, JobListResponse
from ..services.scoring import ScoringService
from ..services.ranking import RankingService
from backend.ml.embedder import get_embedder

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def create_job(
    job_data: JobCreate,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """
    Create a new job posting.
    
    Only recruiters and admins can create jobs.
    """
    # Create job
    job = Job(
        recruiter_id=current_user.id,
        title=job_data.title,
        description=job_data.description,
        location=job_data.location,
        required_skills=job_data.required_skills,
        preferred_skills=job_data.preferred_skills,
        skill_weights=job_data.skill_weights,
        min_experience_years=job_data.min_experience_years,
        max_experience_years=job_data.max_experience_years,
        seniority_level=job_data.seniority_level,
        salary_min=job_data.salary_min,
        salary_max=job_data.salary_max,
        salary_currency=job_data.salary_currency,
        is_active=True
    )
    
    db.add(job)
    db.flush()  # Get the job ID
    
    # Generate embedding for the job
    try:
        embedder = get_embedder()
        job_dict = {
            "title": job.title,
            "description": job.description,
            "required_skills": job.required_skills or [],
            "preferred_skills": job.preferred_skills or [],
            "min_experience_years": job.min_experience_years,
            "seniority_level": job.seniority_level,
            "location": job.location
        }
        embedding_bytes = embedder.add_job(job.id, job_dict)
        job.embedding = embedding_bytes
        job.embedding_text = embedder.create_job_text(job_dict)
    except ImportError:
        pass  # Embedder not available
    except Exception as e:
        print(f"Warning: Could not generate job embedding: {e}")
    
    db.commit()
    db.refresh(job)
    
    return JobResponse(
        id=job.id,
        recruiter_id=job.recruiter_id,
        title=job.title,
        description=job.description,
        location=job.location,
        required_skills=job.required_skills or [],
        preferred_skills=job.preferred_skills or [],
        skill_weights=job.skill_weights or {},
        min_experience_years=job.min_experience_years,
        max_experience_years=job.max_experience_years,
        seniority_level=job.seniority_level,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        is_active=job.is_active,
        created_at=job.created_at,
        updated_at=job.updated_at
    )


@router.get("", response_model=JobListResponse)
async def list_jobs(
    skip: int = 0,
    limit: int = 20,
    is_active: Optional[bool] = True,
    seniority_level: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all job postings.
    
    Candidates see all active jobs.
    Recruiters see only their own jobs.
    Admins see all jobs.
    """
    query = db.query(Job)
    
    # Filter based on role
    if current_user.role == "recruiter":
        query = query.filter(Job.recruiter_id == current_user.id)
    elif current_user.role == "candidate":
        query = query.filter(Job.is_active == True)
    
    # Apply filters
    if is_active is not None:
        query = query.filter(Job.is_active == is_active)
    
    if seniority_level:
        query = query.filter(Job.seniority_level == seniority_level)
    
    # Get total count
    total = query.count()
    
    # Apply pagination
    jobs = query.order_by(Job.created_at.desc()).offset(skip).limit(limit).all()
    
    job_list = [
        JobResponse(
            id=job.id,
            recruiter_id=job.recruiter_id,
            title=job.title,
            description=job.description,
            location=job.location,
            required_skills=job.required_skills or [],
            preferred_skills=job.preferred_skills or [],
            skill_weights=job.skill_weights or {},
            min_experience_years=job.min_experience_years,
            max_experience_years=job.max_experience_years,
            seniority_level=job.seniority_level,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            salary_currency=job.salary_currency,
            is_active=job.is_active,
            created_at=job.created_at,
            updated_at=job.updated_at
        )
        for job in jobs
    ]
    
    return JobListResponse(
        jobs=job_list,
        total=total,
        page=skip // limit + 1 if limit > 0 else 1,
        per_page=limit
    )


@router.get("/my-jobs", response_model=JobListResponse)
async def get_my_jobs(
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """Get all jobs created by the current recruiter."""
    query = db.query(Job).filter(Job.recruiter_id == current_user.id)
    
    total = query.count()
    jobs = query.order_by(Job.created_at.desc()).offset(skip).limit(limit).all()
    
    job_list = [
        JobResponse(
            id=job.id,
            recruiter_id=job.recruiter_id,
            title=job.title,
            description=job.description,
            location=job.location,
            required_skills=job.required_skills or [],
            preferred_skills=job.preferred_skills or [],
            skill_weights=job.skill_weights or {},
            min_experience_years=job.min_experience_years,
            max_experience_years=job.max_experience_years,
            seniority_level=job.seniority_level,
            salary_min=job.salary_min,
            salary_max=job.salary_max,
            salary_currency=job.salary_currency,
            is_active=job.is_active,
            created_at=job.created_at,
            updated_at=job.updated_at
        )
        for job in jobs
    ]
    
    return JobListResponse(
        jobs=job_list,
        total=total,
        page=skip // limit + 1 if limit > 0 else 1,
        per_page=limit
    )


@router.get("/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get a specific job by ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Candidates can only see active jobs
    if current_user.role == "candidate" and not job.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    return JobResponse(
        id=job.id,
        recruiter_id=job.recruiter_id,
        title=job.title,
        description=job.description,
        location=job.location,
        required_skills=job.required_skills or [],
        preferred_skills=job.preferred_skills or [],
        skill_weights=job.skill_weights or {},
        min_experience_years=job.min_experience_years,
        max_experience_years=job.max_experience_years,
        seniority_level=job.seniority_level,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        is_active=job.is_active,
        created_at=job.created_at,
        updated_at=job.updated_at
    )


@router.put("/{job_id}", response_model=JobResponse)
async def update_job(
    job_id: int,
    job_data: JobUpdate,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """Update a job posting."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Only owner or admin can update
    if job.recruiter_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this job"
        )
    
    # Update fields
    update_dict = job_data.model_dump(exclude_unset=True)
    for field, value in update_dict.items():
        if hasattr(job, field) and value is not None:
            setattr(job, field, value)
    
    # Regenerate embedding if skills or description changed
    if any(f in update_dict for f in ["title", "description", "required_skills", "preferred_skills"]):
        try:
            embedder = get_embedder()
            job_dict = {
                "title": job.title,
                "description": job.description,
                "required_skills": job.required_skills or [],
                "preferred_skills": job.preferred_skills or [],
                "min_experience_years": job.min_experience_years,
                "seniority_level": job.seniority_level,
                "location": job.location
            }
            embedding_bytes = embedder.add_job(job.id, job_dict)
            job.embedding = embedding_bytes
            job.embedding_text = embedder.create_job_text(job_dict)
        except Exception:
            pass
    
    db.commit()
    db.refresh(job)
    
    return JobResponse(
        id=job.id,
        recruiter_id=job.recruiter_id,
        title=job.title,
        description=job.description,
        location=job.location,
        required_skills=job.required_skills or [],
        preferred_skills=job.preferred_skills or [],
        skill_weights=job.skill_weights or {},
        min_experience_years=job.min_experience_years,
        max_experience_years=job.max_experience_years,
        seniority_level=job.seniority_level,
        salary_min=job.salary_min,
        salary_max=job.salary_max,
        salary_currency=job.salary_currency,
        is_active=job.is_active,
        created_at=job.created_at,
        updated_at=job.updated_at
    )


@router.delete("/{job_id}")
async def delete_job(
    job_id: int,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """Delete a job posting."""
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Only owner or admin can delete
    if job.recruiter_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to delete this job"
        )
    
    db.delete(job)
    db.commit()
    
    return {"message": "Job deleted successfully"}


@router.get("/{job_id}/ranked-candidates")
async def get_ranked_candidates(
    job_id: int,
    min_score: float = 0,
    limit: int = 50,
    offset: int = 0,
    recalculate: bool = False,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """
    Get ranked candidates for a job posting.
    
    Returns candidates sorted by match score.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Only owner or admin can see candidates
    if job.recruiter_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view candidates for this job"
        )
    
    ranking_service = RankingService(db)
    
    try:
        candidates, total = ranking_service.get_ranked_candidates_for_job(
            job_id,
            min_score=min_score,
            limit=limit,
            offset=offset,
            recalculate=recalculate
        )
        
        return {
            "candidates": candidates,
            "total": total,
            "job_id": job_id,
            "job_title": job.title,
            "page": offset // limit + 1 if limit > 0 else 1,
            "per_page": limit
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/{job_id}/calculate-matches")
async def calculate_job_matches(
    job_id: int,
    current_user: User = Depends(require_role("recruiter", "admin")),
    db: Session = Depends(get_db)
):
    """
    Calculate match scores for all candidates against this job.
    """
    job = db.query(Job).filter(Job.id == job_id).first()
    
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found"
        )
    
    # Only owner or admin
    if job.recruiter_id != current_user.id and current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    
    scoring_service = ScoringService(db)
    matches = scoring_service.calculate_matches_for_job(job_id)
    
    return {
        "message": f"Calculated {len(matches)} matches",
        "job_id": job_id,
        "matches_count": len(matches)
    }
