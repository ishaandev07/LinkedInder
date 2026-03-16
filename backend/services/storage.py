"""
File storage service for CV uploads.
"""
import os
import uuid
import shutil
from typing import Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads")
ALLOWED_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt"}
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB


class StorageService:
    """Service for managing file uploads and storage."""
    
    def __init__(self, base_path: str = UPLOAD_DIR):
        """
        Initialize the storage service.
        
        Args:
            base_path: Base directory for file storage
        """
        self.base_path = base_path
        self._ensure_directories()
    
    def _ensure_directories(self):
        """Create necessary directories if they don't exist."""
        directories = [
            self.base_path,
            os.path.join(self.base_path, "cvs"),
            os.path.join(self.base_path, "temp"),
        ]
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
    
    def _validate_file(self, filename: str, file_size: int) -> None:
        """
        Validate file before upload.
        
        Raises:
            ValueError: If file is invalid
        """
        # Check extension
        ext = os.path.splitext(filename.lower())[1]
        if ext not in ALLOWED_EXTENSIONS:
            raise ValueError(f"File type not allowed. Allowed types: {', '.join(ALLOWED_EXTENSIONS)}")
        
        # Check size
        if file_size > MAX_FILE_SIZE:
            raise ValueError(f"File too large. Maximum size: {MAX_FILE_SIZE / 1024 / 1024}MB")
    
    def _generate_unique_filename(self, original_filename: str, user_id: int) -> str:
        """Generate a unique filename for storage."""
        ext = os.path.splitext(original_filename)[1].lower()
        unique_id = str(uuid.uuid4())[:8]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"cv_{user_id}_{timestamp}_{unique_id}{ext}"
    
    async def save_cv(
        self,
        file_content: bytes,
        original_filename: str,
        user_id: int
    ) -> str:
        """
        Save a CV file to storage.
        
        Args:
            file_content: File content as bytes
            original_filename: Original filename
            user_id: ID of the user uploading the file
            
        Returns:
            Path to the saved file
            
        Raises:
            ValueError: If file validation fails
        """
        self._validate_file(original_filename, len(file_content))
        
        # Generate unique filename
        new_filename = self._generate_unique_filename(original_filename, user_id)
        file_path = os.path.join(self.base_path, "cvs", new_filename)
        
        # Save file
        try:
            with open(file_path, "wb") as f:
                f.write(file_content)
            logger.info(f"Saved CV file: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save CV file: {e}")
            raise ValueError(f"Failed to save file: {str(e)}")
    
    def save_cv_sync(
        self,
        file_content: bytes,
        original_filename: str,
        user_id: int
    ) -> str:
        """Synchronous version of save_cv."""
        self._validate_file(original_filename, len(file_content))
        
        new_filename = self._generate_unique_filename(original_filename, user_id)
        file_path = os.path.join(self.base_path, "cvs", new_filename)
        
        try:
            with open(file_path, "wb") as f:
                f.write(file_content)
            logger.info(f"Saved CV file: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save CV file: {e}")
            raise ValueError(f"Failed to save file: {str(e)}")
    
    def get_file_path(self, filename: str) -> Optional[str]:
        """
        Get full path to a stored file.
        
        Args:
            filename: Name of the file
            
        Returns:
            Full path if file exists, None otherwise
        """
        file_path = os.path.join(self.base_path, "cvs", filename)
        if os.path.exists(file_path):
            return file_path
        return None
    
    def delete_file(self, file_path: str) -> bool:
        """
        Delete a file from storage.
        
        Args:
            file_path: Path to the file to delete
            
        Returns:
            True if deleted successfully, False otherwise
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted file: {file_path}")
                return True
            return False
        except Exception as e:
            logger.error(f"Failed to delete file: {e}")
            return False
    
    def get_file_size(self, file_path: str) -> int:
        """Get file size in bytes."""
        if os.path.exists(file_path):
            return os.path.getsize(file_path)
        return 0
    
    def file_exists(self, file_path: str) -> bool:
        """Check if file exists."""
        return os.path.exists(file_path)
    
    def cleanup_temp_files(self, max_age_hours: int = 24) -> int:
        """
        Clean up temporary files older than max_age_hours.
        
        Returns:
            Number of files deleted
        """
        temp_dir = os.path.join(self.base_path, "temp")
        deleted = 0
        cutoff_time = datetime.now().timestamp() - (max_age_hours * 3600)
        
        try:
            for filename in os.listdir(temp_dir):
                file_path = os.path.join(temp_dir, filename)
                if os.path.getmtime(file_path) < cutoff_time:
                    os.remove(file_path)
                    deleted += 1
            logger.info(f"Cleaned up {deleted} temporary files")
        except Exception as e:
            logger.error(f"Error cleaning up temp files: {e}")
        
        return deleted


# Singleton instance
_storage_service = None


def get_storage_service() -> StorageService:
    """Get or create the storage service singleton."""
    global _storage_service
    if _storage_service is None:
        _storage_service = StorageService()
    return _storage_service
