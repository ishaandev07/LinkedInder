"""
CV upload and processing service.
"""
from typing import Dict, Optional
from sqlalchemy.orm import Session
import logging

from ..models.candidate import Candidate
from ..models.user import User
from backend.ml.parser import get_parser
from backend.ml.embedder import get_embedder
from .storage import get_storage_service

logger = logging.getLogger(__name__)


class CVUploadService:
    """Service for handling CV uploads and processing."""
    
    def __init__(self, db: Session):
        """
        Initialize the CV upload service.
        
        Args:
            db: Database session
        """
        self.db = db
        self.storage = get_storage_service()
        self.parser = get_parser()
    
    async def upload_and_process_cv(
        self,
        file_content: bytes,
        filename: str,
        user_id: int
    ) -> Dict:
        """
        Upload CV file, parse it, and create/update candidate profile.
        
        Args:
            file_content: CV file content as bytes
            filename: Original filename
            user_id: ID of the user uploading the CV
            
        Returns:
            Dictionary with parsed CV data and candidate info
        """
        # Verify user exists and is a candidate
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")
        if user.role != "candidate":
            raise ValueError("Only candidates can upload CVs")
        
        # Save the file
        file_path = self.storage.save_cv_sync(file_content, filename, user_id)
        
        try:
            # Parse the CV
            if filename.lower().endswith('.pdf'):
                parsed_data = self.parser.parse_pdf(file_path)
            else:
                # For non-PDF files, read as text
                text = file_content.decode('utf-8', errors='ignore')
                parsed_data = self.parser.parse(text)
            
            # Create or update candidate profile
            candidate = self._create_or_update_candidate(user_id, file_path, parsed_data)
            
            # Generate and store embedding
            self._generate_embedding(candidate, parsed_data)
            
            self.db.commit()
            
            return {
                "success": True,
                "candidate_id": candidate.id,
                "parsed_data": parsed_data,
                "file_path": file_path
            }
        
        except Exception as e:
            # Clean up file on error
            self.storage.delete_file(file_path)
            logger.error(f"CV processing failed: {e}")
            raise ValueError(f"Failed to process CV: {str(e)}")
    
    def upload_and_process_cv_sync(
        self,
        file_content: bytes,
        filename: str,
        user_id: int
    ) -> Dict:
        """Synchronous version of upload_and_process_cv."""
        # Verify user exists and is a candidate
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("User not found")
        if user.role != "candidate":
            raise ValueError("Only candidates can upload CVs")
        
        # Save the file
        file_path = self.storage.save_cv_sync(file_content, filename, user_id)
        
        try:
            # Parse the CV
            if filename.lower().endswith('.pdf'):
                parsed_data = self.parser.parse_pdf(file_path)
            else:
                text = file_content.decode('utf-8', errors='ignore')
                parsed_data = self.parser.parse(text)
            
            # Create or update candidate profile
            candidate = self._create_or_update_candidate(user_id, file_path, parsed_data)
            
            # Generate and store embedding
            self._generate_embedding(candidate, parsed_data)
            
            self.db.commit()
            
            return {
                "success": True,
                "candidate_id": candidate.id,
                "parsed_data": parsed_data,
                "file_path": file_path
            }
        
        except Exception as e:
            self.storage.delete_file(file_path)
            logger.error(f"CV processing failed: {e}")
            raise ValueError(f"Failed to process CV: {str(e)}")
    
    def _create_or_update_candidate(
        self,
        user_id: int,
        file_path: str,
        parsed_data: Dict
    ) -> Candidate:
        """Create or update candidate profile with parsed data."""
        candidate = self.db.query(Candidate).filter(
            Candidate.user_id == user_id
        ).first()
        
        if candidate:
            # Update existing candidate
            old_cv_path = candidate.cv_file_path
            if old_cv_path and old_cv_path != file_path:
                self.storage.delete_file(old_cv_path)
        else:
            # Create new candidate
            candidate = Candidate(user_id=user_id)
            self.db.add(candidate)
        
        # Update fields
        candidate.cv_file_path = file_path
        candidate.cv_text = parsed_data.get("raw_text", "")[:50000]  # Limit text length
        candidate.name = parsed_data.get("name")
        candidate.email = parsed_data.get("email")
        candidate.phone = parsed_data.get("phone")
        candidate.location = parsed_data.get("location")
        candidate.summary = parsed_data.get("summary")
        candidate.hard_skills = parsed_data.get("hard_skills", [])
        candidate.soft_skills = parsed_data.get("soft_skills", [])
        candidate.experience_years = parsed_data.get("experience_years", 0)
        candidate.experience_details = parsed_data.get("experience_details", [])
        candidate.education = parsed_data.get("education", [])
        candidate.seniority_level = parsed_data.get("seniority_level")
        candidate.company_prestige_score = parsed_data.get("company_prestige_score", 0)
        candidate.certifications = parsed_data.get("certifications", [])
        
        self.db.flush()
        return candidate
    
    def _generate_embedding(self, candidate: Candidate, parsed_data: Dict):
        """Generate and store embedding for candidate."""
        try:
            embedder = get_embedder()
            
            # Create candidate data dict for embedding
            candidate_data = {
                "summary": parsed_data.get("summary"),
                "hard_skills": parsed_data.get("hard_skills", []),
                "soft_skills": parsed_data.get("soft_skills", []),
                "experience_years": parsed_data.get("experience_years", 0),
                "seniority_level": parsed_data.get("seniority_level"),
                "experience_details": parsed_data.get("experience_details", []),
                "education": parsed_data.get("education", []),
                "certifications": parsed_data.get("certifications", [])
            }
            
            # Generate embedding
            embedding_bytes = embedder.add_candidate(candidate.id, candidate_data)
            candidate.embedding = embedding_bytes
            candidate.embedding_text = embedder.create_candidate_text(candidate_data)
            
        except ImportError as e:
            logger.warning(f"Embedding generation skipped: {e}")
        except Exception as e:
            logger.error(f"Failed to generate embedding: {e}")
    
    def get_candidate_by_user(self, user_id: int) -> Optional[Candidate]:
        """Get candidate profile for a user."""
        return self.db.query(Candidate).filter(
            Candidate.user_id == user_id
        ).first()
    
    def delete_cv(self, user_id: int) -> bool:
        """Delete CV and reset candidate profile."""
        candidate = self.get_candidate_by_user(user_id)
        if not candidate:
            return False
        
        # Delete file
        if candidate.cv_file_path:
            self.storage.delete_file(candidate.cv_file_path)
        
        # Reset profile
        candidate.cv_file_path = None
        candidate.cv_text = None
        candidate.embedding = None
        candidate.embedding_text = None
        
        self.db.commit()
        return True
