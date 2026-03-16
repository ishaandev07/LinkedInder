"""
Matching engine that computes comprehensive scores between candidates and jobs.
"""
from typing import Dict, List, Optional
import logging

from backend.ml.utils import (
    normalize_skill,
    calculate_skill_match_score,
    SOFT_SKILLS
)
from backend.ml.embedder import get_embedder

logger = logging.getLogger(__name__)


class MatchScorer:
    """
    Comprehensive matching engine that computes scores based on multiple factors.
    
    Scoring Breakdown (Total: 100 points):
    - Hard Skills Match: 40 points
    - Soft Skills: 15 points
    - Experience Relevance: 20 points
    - Company Prestige: 10 points
    - Seniority Alignment: 10 points
    - Bonus Parameters: 5 points
    """
    
    # Score weights
    HARD_SKILL_WEIGHT = 40
    SOFT_SKILL_WEIGHT = 15
    EXPERIENCE_WEIGHT = 20
    PRESTIGE_WEIGHT = 10
    SENIORITY_WEIGHT = 10
    BONUS_WEIGHT = 5
    
    # Seniority levels in order
    SENIORITY_ORDER = ["junior", "mid", "senior", "lead", "executive"]
    
    def __init__(self):
        """Initialize the match scorer."""
        self.embedder = None
    
    def _get_embedder(self):
        """Lazy load embedder."""
        if self.embedder is None:
            try:
                self.embedder = get_embedder()
            except ImportError:
                logger.warning("Embedder not available, similarity scoring disabled")
        return self.embedder
    
    def calculate_hard_skill_score(
        self,
        candidate_skills: List[str],
        required_skills: List[str],
        preferred_skills: List[str] = None,
        skill_weights: Dict[str, float] = None
    ) -> Dict:
        """
        Calculate hard skill match score (max 40 points).
        
        Returns:
            Dictionary with score, matched_skills, missing_skills
        """
        result = calculate_skill_match_score(
            candidate_skills,
            required_skills,
            preferred_skills,
            skill_weights
        )
        
        # Scale to max 40 points
        score = (result["score"] / 100) * self.HARD_SKILL_WEIGHT
        
        return {
            "score": round(score, 2),
            "matched_skills": result["matched_skills"],
            "missing_skills": result["missing_skills"],
            "match_percentage": round(result["match_percentage"], 2)
        }
    
    def calculate_soft_skill_score(
        self,
        candidate_soft_skills: List[str],
        job_description: str = ""
    ) -> Dict:
        """
        Calculate soft skill score (max 15 points).
        
        Evaluates presence of valuable soft skills.
        """
        if not candidate_soft_skills:
            return {"score": 0, "matched_skills": []}
        
        # Normalize skills
        candidate_set = {s.lower() for s in candidate_soft_skills}
        
        # Important soft skills for most jobs
        important_skills = {
            "communication", "teamwork", "leadership", "problem solving",
            "analytical", "adaptability", "time management", "collaboration"
        }
        
        # Check for matches
        matched = []
        for skill in candidate_set:
            if skill in SOFT_SKILLS or any(imp in skill for imp in important_skills):
                matched.append(skill.title())
        
        # Score based on number of relevant soft skills (diminishing returns)
        count = len(matched)
        if count >= 6:
            score = self.SOFT_SKILL_WEIGHT  # Full points
        elif count >= 4:
            score = self.SOFT_SKILL_WEIGHT * 0.8
        elif count >= 2:
            score = self.SOFT_SKILL_WEIGHT * 0.6
        elif count >= 1:
            score = self.SOFT_SKILL_WEIGHT * 0.4
        else:
            score = 0
        
        return {
            "score": round(score, 2),
            "matched_skills": matched
        }
    
    def calculate_experience_score(
        self,
        candidate_years: float,
        min_required_years: int,
        max_required_years: Optional[int] = None
    ) -> Dict:
        """
        Calculate experience relevance score (max 20 points).
        
        Rewards candidates who meet or exceed requirements,
        with diminishing returns for overqualification.
        """
        if min_required_years <= 0:
            # No experience requirement
            return {
                "score": self.EXPERIENCE_WEIGHT,
                "years_match": True,
                "detail": "No experience requirement"
            }
        
        max_years = max_required_years or (min_required_years + 5)
        
        if candidate_years >= min_required_years:
            if candidate_years <= max_years:
                # Perfect match
                score = self.EXPERIENCE_WEIGHT
                detail = "Perfect experience match"
            else:
                # Overqualified - slight penalty
                over_years = candidate_years - max_years
                penalty = min(over_years * 0.5, 5)  # Max 5 points penalty
                score = self.EXPERIENCE_WEIGHT - penalty
                detail = f"Overqualified by {over_years:.1f} years"
        else:
            # Underqualified
            deficit = min_required_years - candidate_years
            if deficit <= 1:
                score = self.EXPERIENCE_WEIGHT * 0.7
                detail = "Slightly under experience requirement"
            elif deficit <= 2:
                score = self.EXPERIENCE_WEIGHT * 0.5
                detail = "Under experience requirement"
            elif deficit <= 3:
                score = self.EXPERIENCE_WEIGHT * 0.3
                detail = "Significantly under experience requirement"
            else:
                score = self.EXPERIENCE_WEIGHT * 0.1
                detail = "Does not meet experience requirement"
        
        return {
            "score": round(max(score, 0), 2),
            "years_match": candidate_years >= min_required_years,
            "candidate_years": candidate_years,
            "required_years": min_required_years,
            "detail": detail
        }
    
    def calculate_prestige_score(
        self,
        candidate_prestige: float
    ) -> Dict:
        """
        Calculate company prestige score (max 10 points).
        
        Based on average prestige of previous employers.
        """
        # candidate_prestige is on 0-10 scale
        score = (candidate_prestige / 10) * self.PRESTIGE_WEIGHT
        
        return {
            "score": round(score, 2),
            "prestige_rating": candidate_prestige
        }
    
    def calculate_seniority_score(
        self,
        candidate_seniority: str,
        job_seniority: str
    ) -> Dict:
        """
        Calculate seniority alignment score (max 10 points).
        
        Rewards exact matches, penalizes mismatches.
        """
        if not job_seniority:
            # No seniority requirement
            return {
                "score": self.SENIORITY_WEIGHT,
                "match": True,
                "detail": "No seniority requirement"
            }
        
        candidate_level = candidate_seniority.lower() if candidate_seniority else "mid"
        job_level = job_seniority.lower()
        
        try:
            candidate_idx = self.SENIORITY_ORDER.index(candidate_level)
        except ValueError:
            candidate_idx = 1  # Default to mid
        
        try:
            job_idx = self.SENIORITY_ORDER.index(job_level)
        except ValueError:
            job_idx = 1
        
        diff = candidate_idx - job_idx
        
        if diff == 0:
            score = self.SENIORITY_WEIGHT
            detail = "Perfect seniority match"
        elif diff == 1:
            score = self.SENIORITY_WEIGHT * 0.8
            detail = "Slightly overqualified"
        elif diff == -1:
            score = self.SENIORITY_WEIGHT * 0.6
            detail = "Slightly underqualified"
        elif diff > 1:
            score = self.SENIORITY_WEIGHT * 0.5
            detail = "Overqualified for position"
        else:
            score = self.SENIORITY_WEIGHT * 0.3
            detail = "Underqualified for position"
        
        return {
            "score": round(score, 2),
            "match": diff == 0,
            "candidate_level": candidate_level,
            "job_level": job_level,
            "detail": detail
        }
    
    def calculate_bonus_score(
        self,
        candidate_data: Dict,
        job_data: Dict
    ) -> Dict:
        """
        Calculate bonus parameters score (max 5 points).
        
        Includes: location match, certifications, education.
        """
        score = 0
        bonuses = []
        
        # Location match (1 point)
        candidate_location = (candidate_data.get("location") or "").lower()
        job_location = (job_data.get("location") or "").lower()
        
        if job_location:
            if "remote" in job_location or not job_location:
                score += 1
                bonuses.append("Remote-friendly position")
            elif candidate_location and (
                candidate_location in job_location or
                job_location in candidate_location
            ):
                score += 1
                bonuses.append("Location match")
        else:
            score += 1  # No location requirement
        
        # Certifications (2 points)
        certifications = candidate_data.get("certifications") or []
        if certifications:
            cert_score = min(len(certifications) * 0.5, 2)
            score += cert_score
            bonuses.append(f"{len(certifications)} certifications")
        
        # Education (2 points)
        education = candidate_data.get("education") or []
        if education:
            for edu in education:
                degree = (edu.get("degree") or "").lower()
                if any(d in degree for d in ["phd", "doctorate", "master", "mba"]):
                    score += 2
                    bonuses.append("Advanced degree")
                    break
                elif any(d in degree for d in ["bachelor", "bs", "ba", "bsc"]):
                    score += 1
                    bonuses.append("Bachelor's degree")
                    break
        
        return {
            "score": round(min(score, self.BONUS_WEIGHT), 2),
            "bonuses": bonuses
        }
    
    def calculate_embedding_similarity(
        self,
        candidate_embedding: Optional[bytes],
        job_embedding: Optional[bytes]
    ) -> float:
        """
        Calculate embedding similarity between candidate and job.
        """
        if not candidate_embedding or not job_embedding:
            return 0.0
        
        embedder = self._get_embedder()
        if embedder is None:
            return 0.0
        
        try:
            return embedder.compute_similarity(candidate_embedding, job_embedding)
        except Exception as e:
            logger.warning(f"Could not compute embedding similarity: {e}")
            return 0.0
    
    def calculate_match_score(
        self,
        candidate_data: Dict,
        job_data: Dict,
        candidate_embedding: Optional[bytes] = None,
        job_embedding: Optional[bytes] = None
    ) -> Dict:
        """
        Calculate comprehensive match score between candidate and job.
        
        Args:
            candidate_data: Dictionary with candidate information
            job_data: Dictionary with job information
            candidate_embedding: Optional pre-computed candidate embedding
            job_embedding: Optional pre-computed job embedding
            
        Returns:
            Dictionary with total score and detailed breakdown
        """
        # Calculate individual scores
        hard_skill_result = self.calculate_hard_skill_score(
            candidate_data.get("hard_skills") or [],
            job_data.get("required_skills") or [],
            job_data.get("preferred_skills") or [],
            job_data.get("skill_weights") or {}
        )
        
        soft_skill_result = self.calculate_soft_skill_score(
            candidate_data.get("soft_skills") or [],
            job_data.get("description") or ""
        )
        
        experience_result = self.calculate_experience_score(
            candidate_data.get("experience_years") or 0,
            job_data.get("min_experience_years") or 0,
            job_data.get("max_experience_years")
        )
        
        prestige_result = self.calculate_prestige_score(
            candidate_data.get("company_prestige_score") or 0
        )
        
        seniority_result = self.calculate_seniority_score(
            candidate_data.get("seniority_level") or "mid",
            job_data.get("seniority_level") or ""
        )
        
        bonus_result = self.calculate_bonus_score(candidate_data, job_data)
        
        # Calculate embedding similarity
        embedding_similarity = self.calculate_embedding_similarity(
            candidate_embedding,
            job_embedding
        )
        
        # Calculate total score
        total_score = (
            hard_skill_result["score"] +
            soft_skill_result["score"] +
            experience_result["score"] +
            prestige_result["score"] +
            seniority_result["score"] +
            bonus_result["score"]
        )
        
        return {
            "total_score": round(total_score, 2),
            "hard_skill_score": hard_skill_result["score"],
            "soft_skill_score": soft_skill_result["score"],
            "experience_score": experience_result["score"],
            "prestige_score": prestige_result["score"],
            "seniority_score": seniority_result["score"],
            "bonus_score": bonus_result["score"],
            "embedding_similarity": round(embedding_similarity, 4),
            "matched_skills": hard_skill_result["matched_skills"],
            "missing_skills": hard_skill_result["missing_skills"],
            "score_breakdown": {
                "hard_skills": hard_skill_result,
                "soft_skills": soft_skill_result,
                "experience": experience_result,
                "prestige": prestige_result,
                "seniority": seniority_result,
                "bonus": bonus_result
            }
        }


# Singleton instance
_scorer = None


def get_scorer() -> MatchScorer:
    """Get or create the match scorer singleton."""
    global _scorer
    if _scorer is None:
        _scorer = MatchScorer()
    return _scorer


def compute_match(
    candidate_data: Dict,
    job_data: Dict,
    candidate_embedding: Optional[bytes] = None,
    job_embedding: Optional[bytes] = None
) -> Dict:
    """
    Convenience function to compute match score.
    
    Args:
        candidate_data: Dictionary with candidate information
        job_data: Dictionary with job information
        candidate_embedding: Optional pre-computed candidate embedding
        job_embedding: Optional pre-computed job embedding
        
    Returns:
        Dictionary with total score and detailed breakdown
    """
    scorer = get_scorer()
    return scorer.calculate_match_score(
        candidate_data,
        job_data,
        candidate_embedding,
        job_embedding
    )
