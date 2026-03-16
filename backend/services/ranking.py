"""
Ranking service for sorting and filtering candidates/jobs.
"""
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc
import logging

from ..models.candidate import Candidate
from ..models.job import Job
from ..models.match import Match
from .scoring import ScoringService
from backend.ml.embedder import get_embedder

logger = logging.getLogger(__name__)


class RankingService:
    """Service for ranking candidates and jobs."""
    
    def __init__(self, db: Session):
        """
        Initialize the ranking service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.scoring_service = ScoringService(db)
    
    def get_ranked_candidates_for_job(
        self,
        job_id: int,
        min_score: float = 0,
        limit: int = 100,
        offset: int = 0,
        recalculate: bool = False
    ) -> Tuple[List[Dict], int]:
        """
        Get ranked candidates for a job posting.
        
        Args:
            job_id: ID of the job
            min_score: Minimum score threshold
            limit: Maximum number of results
            offset: Offset for pagination
            recalculate: Whether to recalculate scores
            
        Returns:
            Tuple of (list of ranked candidates with scores, total count)
        """
        job = self.db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        # Optionally recalculate all matches
        if recalculate:
            self.scoring_service.calculate_matches_for_job(job_id)
        
        # Query matches with scores
        query = self.db.query(Match, Candidate).join(
            Candidate, Match.candidate_id == Candidate.id
        ).filter(
            Match.job_id == job_id,
            Match.total_score >= min_score
        ).order_by(desc(Match.total_score))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        results = query.offset(offset).limit(limit).all()
        
        # Format results
        ranked_candidates = []
        for rank, (match, candidate) in enumerate(results, start=offset + 1):
            ranked_candidates.append({
                "rank": rank,
                "candidate_id": candidate.id,
                "candidate_name": candidate.name,
                "candidate_email": candidate.email,
                "candidate_location": candidate.location,
                "seniority_level": candidate.seniority_level,
                "experience_years": candidate.experience_years,
                "hard_skills": candidate.hard_skills or [],
                "soft_skills": candidate.soft_skills or [],
                "total_score": round(match.total_score, 2),
                "hard_skill_score": round(match.hard_skill_score, 2),
                "soft_skill_score": round(match.soft_skill_score, 2),
                "experience_score": round(match.experience_score, 2),
                "prestige_score": round(match.prestige_score, 2),
                "seniority_score": round(match.seniority_score, 2),
                "bonus_score": round(match.bonus_score, 2),
                "matched_skills": match.matched_skills or [],
                "missing_skills": match.missing_skills or [],
                "status": match.status,
                "is_shortlisted": match.is_shortlisted,
                "match_id": match.id
            })
        
        return ranked_candidates, total
    
    def get_ranked_jobs_for_candidate(
        self,
        candidate_id: int,
        min_score: float = 0,
        limit: int = 100,
        offset: int = 0,
        recalculate: bool = False
    ) -> Tuple[List[Dict], int]:
        """
        Get ranked jobs for a candidate.
        
        Args:
            candidate_id: ID of the candidate
            min_score: Minimum score threshold
            limit: Maximum number of results
            offset: Offset for pagination
            recalculate: Whether to recalculate scores
            
        Returns:
            Tuple of (list of ranked jobs with scores, total count)
        """
        candidate = self.db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise ValueError(f"Candidate {candidate_id} not found")
        
        # Optionally recalculate all matches
        if recalculate:
            self.scoring_service.calculate_matches_for_candidate(candidate_id)
        
        # Query matches with scores
        query = self.db.query(Match, Job).join(
            Job, Match.job_id == Job.id
        ).filter(
            Match.candidate_id == candidate_id,
            Match.total_score >= min_score,
            Job.is_active == True
        ).order_by(desc(Match.total_score))
        
        # Get total count
        total = query.count()
        
        # Apply pagination
        results = query.offset(offset).limit(limit).all()
        
        # Format results
        ranked_jobs = []
        for rank, (match, job) in enumerate(results, start=offset + 1):
            ranked_jobs.append({
                "rank": rank,
                "job_id": job.id,
                "job_title": job.title,
                "job_description": job.description[:200] + "..." if len(job.description) > 200 else job.description,
                "location": job.location,
                "required_skills": job.required_skills or [],
                "preferred_skills": job.preferred_skills or [],
                "min_experience_years": job.min_experience_years,
                "max_experience_years": job.max_experience_years,
                "seniority_level": job.seniority_level,
                "salary_min": job.salary_min,
                "salary_max": job.salary_max,
                "total_score": round(match.total_score, 2),
                "hard_skill_score": round(match.hard_skill_score, 2),
                "soft_skill_score": round(match.soft_skill_score, 2),
                "experience_score": round(match.experience_score, 2),
                "prestige_score": round(match.prestige_score, 2),
                "seniority_score": round(match.seniority_score, 2),
                "bonus_score": round(match.bonus_score, 2),
                "matched_skills": match.matched_skills or [],
                "missing_skills": match.missing_skills or [],
                "status": match.status,
                "candidate_interested": match.candidate_interested,
                "match_id": match.id
            })
        
        return ranked_jobs, total
    
    def search_candidates_by_skills(
        self,
        skills: List[str],
        min_match_percentage: float = 50,
        limit: int = 50
    ) -> List[Dict]:
        """
        Search candidates by required skills.
        
        Args:
            skills: List of required skills
            min_match_percentage: Minimum percentage of skills to match
            limit: Maximum number of results
            
        Returns:
            List of matching candidates
        """
        # Get all candidates
        candidates = self.db.query(Candidate).filter(
            Candidate.cv_file_path.isnot(None)
        ).all()
        
        skill_set = {s.lower() for s in skills}
        results = []
        
        for candidate in candidates:
            candidate_skills = {s.lower() for s in (candidate.hard_skills or [])}
            matched = candidate_skills & skill_set
            
            if skill_set:
                match_percentage = (len(matched) / len(skill_set)) * 100
            else:
                match_percentage = 100
            
            if match_percentage >= min_match_percentage:
                results.append({
                    "candidate_id": candidate.id,
                    "candidate_name": candidate.name,
                    "matched_skills": list(matched),
                    "missing_skills": list(skill_set - matched),
                    "match_percentage": round(match_percentage, 2),
                    "all_skills": candidate.hard_skills or []
                })
        
        # Sort by match percentage
        results.sort(key=lambda x: x["match_percentage"], reverse=True)
        return results[:limit]
    
    def get_top_candidates_by_embedding(
        self,
        job_id: int,
        top_k: int = 50
    ) -> List[Tuple[int, float]]:
        """
        Get top candidates for a job using embedding similarity.
        
        Args:
            job_id: ID of the job
            top_k: Number of top candidates to return
            
        Returns:
            List of (candidate_id, similarity_score) tuples
        """
        job = self.db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        try:
            embedder = get_embedder()
            
            job_data = {
                "title": job.title,
                "description": job.description,
                "required_skills": job.required_skills or [],
                "preferred_skills": job.preferred_skills or [],
                "min_experience_years": job.min_experience_years,
                "seniority_level": job.seniority_level,
                "location": job.location
            }
            
            return embedder.search_candidates_for_job(job_data, top_k)
        
        except ImportError:
            logger.warning("Embedder not available")
            return []
    
    def shortlist_candidate(
        self,
        match_id: int,
        shortlist: bool = True
    ) -> Match:
        """Shortlist or unshortlist a candidate."""
        match = self.db.query(Match).filter(Match.id == match_id).first()
        if not match:
            raise ValueError(f"Match {match_id} not found")
        
        match.is_shortlisted = shortlist
        if shortlist:
            match.status = "shortlisted"
        elif match.status == "shortlisted":
            match.status = "viewed"
        
        self.db.commit()
        return match
    
    def update_match_status(
        self,
        match_id: int,
        status: str
    ) -> Match:
        """Update match status."""
        valid_statuses = ["pending", "viewed", "shortlisted", "rejected", "hired"]
        if status not in valid_statuses:
            raise ValueError(f"Invalid status. Must be one of: {valid_statuses}")
        
        match = self.db.query(Match).filter(Match.id == match_id).first()
        if not match:
            raise ValueError(f"Match {match_id} not found")
        
        match.status = status
        if status == "shortlisted":
            match.is_shortlisted = True
        
        self.db.commit()
        return match
    
    def express_interest(
        self,
        match_id: int,
        is_candidate: bool,
        interested: bool
    ) -> Match:
        """Express interest from candidate or recruiter."""
        match = self.db.query(Match).filter(Match.id == match_id).first()
        if not match:
            raise ValueError(f"Match {match_id} not found")
        
        if is_candidate:
            match.candidate_interested = interested
        else:
            match.recruiter_interested = interested
        
        self.db.commit()
        return match
