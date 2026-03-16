"""
Scoring service for calculating match scores.
"""
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
import logging

from ..models.candidate import Candidate
from ..models.job import Job
from ..models.match import Match
from backend.ml.matcher import compute_match, get_scorer

logger = logging.getLogger(__name__)


class ScoringService:
    """Service for calculating and managing match scores."""
    
    def __init__(self, db: Session):
        """
        Initialize the scoring service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.scorer = get_scorer()
    
    def calculate_match(
        self,
        candidate: Candidate,
        job: Job
    ) -> Dict:
        """
        Calculate match score between a candidate and job.
        
        Args:
            candidate: Candidate model instance
            job: Job model instance
            
        Returns:
            Dictionary with score breakdown
        """
        # Prepare candidate data
        candidate_data = {
            "hard_skills": candidate.hard_skills or [],
            "soft_skills": candidate.soft_skills or [],
            "experience_years": candidate.experience_years or 0,
            "seniority_level": candidate.seniority_level,
            "company_prestige_score": candidate.company_prestige_score or 0,
            "location": candidate.location,
            "education": candidate.education or [],
            "certifications": candidate.certifications or [],
            "summary": candidate.summary
        }
        
        # Prepare job data
        job_data = {
            "title": job.title,
            "description": job.description,
            "required_skills": job.required_skills or [],
            "preferred_skills": job.preferred_skills or [],
            "skill_weights": job.skill_weights or {},
            "min_experience_years": job.min_experience_years or 0,
            "max_experience_years": job.max_experience_years,
            "seniority_level": job.seniority_level,
            "location": job.location
        }
        
        # Calculate match
        result = compute_match(
            candidate_data,
            job_data,
            candidate.embedding,
            job.embedding
        )
        
        return result
    
    def create_or_update_match(
        self,
        candidate_id: int,
        job_id: int
    ) -> Match:
        """
        Create or update a match record between candidate and job.
        
        Args:
            candidate_id: ID of the candidate
            job_id: ID of the job
            
        Returns:
            Match model instance
        """
        # Get candidate and job
        candidate = self.db.query(Candidate).filter(Candidate.id == candidate_id).first()
        job = self.db.query(Job).filter(Job.id == job_id).first()
        
        if not candidate:
            raise ValueError(f"Candidate {candidate_id} not found")
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        # Calculate match score
        score_result = self.calculate_match(candidate, job)
        
        # Find or create match record
        match = self.db.query(Match).filter(
            Match.candidate_id == candidate_id,
            Match.job_id == job_id
        ).first()
        
        if not match:
            match = Match(
                candidate_id=candidate_id,
                job_id=job_id
            )
            self.db.add(match)
        
        # Update scores
        match.total_score = score_result["total_score"]
        match.hard_skill_score = score_result["hard_skill_score"]
        match.soft_skill_score = score_result["soft_skill_score"]
        match.experience_score = score_result["experience_score"]
        match.prestige_score = score_result["prestige_score"]
        match.seniority_score = score_result["seniority_score"]
        match.bonus_score = score_result["bonus_score"]
        match.embedding_similarity = score_result["embedding_similarity"]
        match.matched_skills = score_result["matched_skills"]
        match.missing_skills = score_result["missing_skills"]
        match.score_breakdown = score_result["score_breakdown"]
        
        self.db.flush()
        return match
    
    def calculate_matches_for_job(self, job_id: int) -> List[Match]:
        """
        Calculate match scores for all candidates against a job.
        
        Args:
            job_id: ID of the job
            
        Returns:
            List of Match instances
        """
        job = self.db.query(Job).filter(Job.id == job_id).first()
        if not job:
            raise ValueError(f"Job {job_id} not found")
        
        # Get all candidates with profiles
        candidates = self.db.query(Candidate).filter(
            Candidate.cv_file_path.isnot(None)
        ).all()
        
        matches = []
        for candidate in candidates:
            try:
                match = self.create_or_update_match(candidate.id, job_id)
                matches.append(match)
            except Exception as e:
                logger.error(f"Failed to create match for candidate {candidate.id}: {e}")
        
        self.db.commit()
        return matches
    
    def calculate_matches_for_candidate(self, candidate_id: int) -> List[Match]:
        """
        Calculate match scores for all jobs against a candidate.
        
        Args:
            candidate_id: ID of the candidate
            
        Returns:
            List of Match instances
        """
        candidate = self.db.query(Candidate).filter(Candidate.id == candidate_id).first()
        if not candidate:
            raise ValueError(f"Candidate {candidate_id} not found")
        
        # Get all active jobs
        jobs = self.db.query(Job).filter(Job.is_active == True).all()
        
        matches = []
        for job in jobs:
            try:
                match = self.create_or_update_match(candidate_id, job.id)
                matches.append(match)
            except Exception as e:
                logger.error(f"Failed to create match for job {job.id}: {e}")
        
        self.db.commit()
        return matches
    
    def get_match(self, candidate_id: int, job_id: int) -> Optional[Match]:
        """Get existing match between candidate and job."""
        return self.db.query(Match).filter(
            Match.candidate_id == candidate_id,
            Match.job_id == job_id
        ).first()
    
    def recalculate_all_matches(self):
        """Recalculate all match scores (admin function)."""
        matches = self.db.query(Match).all()
        updated = 0
        
        for match in matches:
            try:
                candidate = self.db.query(Candidate).filter(
                    Candidate.id == match.candidate_id
                ).first()
                job = self.db.query(Job).filter(Job.id == match.job_id).first()
                
                if candidate and job:
                    score_result = self.calculate_match(candidate, job)
                    match.total_score = score_result["total_score"]
                    match.hard_skill_score = score_result["hard_skill_score"]
                    match.soft_skill_score = score_result["soft_skill_score"]
                    match.experience_score = score_result["experience_score"]
                    match.prestige_score = score_result["prestige_score"]
                    match.seniority_score = score_result["seniority_score"]
                    match.bonus_score = score_result["bonus_score"]
                    match.embedding_similarity = score_result["embedding_similarity"]
                    match.matched_skills = score_result["matched_skills"]
                    match.missing_skills = score_result["missing_skills"]
                    match.score_breakdown = score_result["score_breakdown"]
                    updated += 1
            except Exception as e:
                logger.error(f"Failed to recalculate match {match.id}: {e}")
        
        self.db.commit()
        return updated
