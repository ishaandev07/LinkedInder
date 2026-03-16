"""
Embeddings generator using SentenceTransformers and FAISS vector store.
"""
import os
import pickle
import numpy as np
from typing import List, Dict, Optional, Tuple
import logging

try:
    from sentence_transformers import SentenceTransformer
except ImportError:
    SentenceTransformer = None

try:
    import faiss
except ImportError:
    faiss = None

logger = logging.getLogger(__name__)

# Default model - MiniLM is fast and effective
DEFAULT_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
FAISS_INDEX_PATH = os.getenv("FAISS_INDEX_PATH", "faiss_data")


class Embedder:
    """
    Embedding generator and vector store manager using SentenceTransformers and FAISS.
    """
    
    def __init__(self, model_name: str = DEFAULT_MODEL):
        """
        Initialize the embedder.
        
        Args:
            model_name: Name of the SentenceTransformer model to use
        """
        if SentenceTransformer is None:
            raise ImportError("sentence-transformers is required. Install with: pip install sentence-transformers")
        
        if faiss is None:
            raise ImportError("faiss is required. Install with: pip install faiss-cpu")
        
        logger.info(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()
        
        # FAISS indexes for candidates and jobs
        self.candidate_index = None
        self.job_index = None
        self.candidate_ids = []  # Maps index position to candidate ID
        self.job_ids = []  # Maps index position to job ID
        
        # Ensure storage directory exists
        os.makedirs(FAISS_INDEX_PATH, exist_ok=True)
        
        # Try to load existing indexes
        self._load_indexes()
    
    def _load_indexes(self):
        """Load existing FAISS indexes from disk."""
        candidate_index_path = os.path.join(FAISS_INDEX_PATH, "candidates.index")
        candidate_ids_path = os.path.join(FAISS_INDEX_PATH, "candidate_ids.pkl")
        job_index_path = os.path.join(FAISS_INDEX_PATH, "jobs.index")
        job_ids_path = os.path.join(FAISS_INDEX_PATH, "job_ids.pkl")
        
        try:
            if os.path.exists(candidate_index_path):
                self.candidate_index = faiss.read_index(candidate_index_path)
                with open(candidate_ids_path, 'rb') as f:
                    self.candidate_ids = pickle.load(f)
                logger.info(f"Loaded candidate index with {self.candidate_index.ntotal} vectors")
            else:
                self.candidate_index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
        except Exception as e:
            logger.warning(f"Could not load candidate index: {e}")
            self.candidate_index = faiss.IndexFlatIP(self.dimension)
        
        try:
            if os.path.exists(job_index_path):
                self.job_index = faiss.read_index(job_index_path)
                with open(job_ids_path, 'rb') as f:
                    self.job_ids = pickle.load(f)
                logger.info(f"Loaded job index with {self.job_index.ntotal} vectors")
            else:
                self.job_index = faiss.IndexFlatIP(self.dimension)
        except Exception as e:
            logger.warning(f"Could not load job index: {e}")
            self.job_index = faiss.IndexFlatIP(self.dimension)
    
    def _save_indexes(self):
        """Save FAISS indexes to disk."""
        try:
            faiss.write_index(self.candidate_index, os.path.join(FAISS_INDEX_PATH, "candidates.index"))
            with open(os.path.join(FAISS_INDEX_PATH, "candidate_ids.pkl"), 'wb') as f:
                pickle.dump(self.candidate_ids, f)
            
            faiss.write_index(self.job_index, os.path.join(FAISS_INDEX_PATH, "jobs.index"))
            with open(os.path.join(FAISS_INDEX_PATH, "job_ids.pkl"), 'wb') as f:
                pickle.dump(self.job_ids, f)
            
            logger.info("Saved FAISS indexes to disk")
        except Exception as e:
            logger.error(f"Failed to save indexes: {e}")
    
    def create_embedding(self, text: str) -> np.ndarray:
        """
        Create embedding vector for text.
        
        Args:
            text: Text to embed
            
        Returns:
            Normalized embedding vector
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        # Normalize for cosine similarity (FAISS IndexFlatIP)
        embedding = embedding / np.linalg.norm(embedding)
        return embedding.astype('float32')
    
    def create_candidate_text(self, candidate_data: Dict) -> str:
        """
        Create text representation of candidate for embedding.
        
        Args:
            candidate_data: Dictionary with candidate information
            
        Returns:
            Text string for embedding
        """
        parts = []
        
        if candidate_data.get("summary"):
            parts.append(f"Summary: {candidate_data['summary']}")
        
        if candidate_data.get("hard_skills"):
            skills = ", ".join(candidate_data["hard_skills"])
            parts.append(f"Technical Skills: {skills}")
        
        if candidate_data.get("soft_skills"):
            skills = ", ".join(candidate_data["soft_skills"])
            parts.append(f"Soft Skills: {skills}")
        
        if candidate_data.get("experience_years"):
            parts.append(f"Experience: {candidate_data['experience_years']} years")
        
        if candidate_data.get("seniority_level"):
            parts.append(f"Seniority: {candidate_data['seniority_level']}")
        
        if candidate_data.get("experience_details"):
            for exp in candidate_data["experience_details"][:3]:
                if exp.get("company"):
                    parts.append(f"Worked at {exp['company']}")
                if exp.get("title"):
                    parts.append(f"Role: {exp['title']}")
        
        if candidate_data.get("education"):
            for edu in candidate_data["education"][:2]:
                if edu.get("degree") and edu.get("field_of_study"):
                    parts.append(f"Education: {edu['degree']} in {edu['field_of_study']}")
        
        if candidate_data.get("certifications"):
            certs = ", ".join(candidate_data["certifications"][:5])
            parts.append(f"Certifications: {certs}")
        
        return " | ".join(parts)
    
    def create_job_text(self, job_data: Dict) -> str:
        """
        Create text representation of job for embedding.
        
        Args:
            job_data: Dictionary with job information
            
        Returns:
            Text string for embedding
        """
        parts = []
        
        if job_data.get("title"):
            parts.append(f"Position: {job_data['title']}")
        
        if job_data.get("description"):
            # Truncate long descriptions
            desc = job_data["description"][:500]
            parts.append(f"Description: {desc}")
        
        if job_data.get("required_skills"):
            skills = ", ".join(job_data["required_skills"])
            parts.append(f"Required Skills: {skills}")
        
        if job_data.get("preferred_skills"):
            skills = ", ".join(job_data["preferred_skills"])
            parts.append(f"Preferred Skills: {skills}")
        
        if job_data.get("min_experience_years"):
            exp = job_data["min_experience_years"]
            max_exp = job_data.get("max_experience_years", "")
            if max_exp:
                parts.append(f"Experience Required: {exp}-{max_exp} years")
            else:
                parts.append(f"Experience Required: {exp}+ years")
        
        if job_data.get("seniority_level"):
            parts.append(f"Seniority Level: {job_data['seniority_level']}")
        
        if job_data.get("location"):
            parts.append(f"Location: {job_data['location']}")
        
        return " | ".join(parts)
    
    def add_candidate(self, candidate_id: int, candidate_data: Dict) -> bytes:
        """
        Add or update candidate embedding in FAISS index.
        
        Args:
            candidate_id: Unique candidate ID
            candidate_data: Dictionary with candidate information
            
        Returns:
            Embedding as bytes for database storage
        """
        # Remove existing entry if present
        if candidate_id in self.candidate_ids:
            self._remove_from_index('candidate', candidate_id)
        
        # Create embedding
        text = self.create_candidate_text(candidate_data)
        embedding = self.create_embedding(text)
        
        # Add to index
        self.candidate_index.add(embedding.reshape(1, -1))
        self.candidate_ids.append(candidate_id)
        
        # Save indexes
        self._save_indexes()
        
        return embedding.tobytes()
    
    def add_job(self, job_id: int, job_data: Dict) -> bytes:
        """
        Add or update job embedding in FAISS index.
        
        Args:
            job_id: Unique job ID
            job_data: Dictionary with job information
            
        Returns:
            Embedding as bytes for database storage
        """
        # Remove existing entry if present
        if job_id in self.job_ids:
            self._remove_from_index('job', job_id)
        
        # Create embedding
        text = self.create_job_text(job_data)
        embedding = self.create_embedding(text)
        
        # Add to index
        self.job_index.add(embedding.reshape(1, -1))
        self.job_ids.append(job_id)
        
        # Save indexes
        self._save_indexes()
        
        return embedding.tobytes()
    
    def _remove_from_index(self, index_type: str, item_id: int):
        """Remove an item from the FAISS index."""
        # FAISS doesn't support direct removal, so we rebuild the index
        if index_type == 'candidate':
            if item_id in self.candidate_ids:
                idx = self.candidate_ids.index(item_id)
                self.candidate_ids.pop(idx)
                # Rebuild index (not efficient for large indexes)
                if self.candidate_index.ntotal > 0:
                    vectors = faiss.vector_to_array(self.candidate_index.reconstruct_batch(list(range(self.candidate_index.ntotal))))
                    vectors = vectors.reshape(-1, self.dimension)
                    vectors = np.delete(vectors, idx, axis=0)
                    self.candidate_index = faiss.IndexFlatIP(self.dimension)
                    if len(vectors) > 0:
                        self.candidate_index.add(vectors)
        else:
            if item_id in self.job_ids:
                idx = self.job_ids.index(item_id)
                self.job_ids.pop(idx)
                if self.job_index.ntotal > 0:
                    vectors = faiss.vector_to_array(self.job_index.reconstruct_batch(list(range(self.job_index.ntotal))))
                    vectors = vectors.reshape(-1, self.dimension)
                    vectors = np.delete(vectors, idx, axis=0)
                    self.job_index = faiss.IndexFlatIP(self.dimension)
                    if len(vectors) > 0:
                        self.job_index.add(vectors)
    
    def search_candidates_for_job(
        self,
        job_data: Dict,
        top_k: int = 50
    ) -> List[Tuple[int, float]]:
        """
        Search for candidates matching a job.
        
        Args:
            job_data: Dictionary with job information
            top_k: Number of results to return
            
        Returns:
            List of (candidate_id, similarity_score) tuples
        """
        if self.candidate_index.ntotal == 0:
            return []
        
        # Create job embedding
        text = self.create_job_text(job_data)
        query_embedding = self.create_embedding(text).reshape(1, -1)
        
        # Search
        k = min(top_k, self.candidate_index.ntotal)
        distances, indices = self.candidate_index.search(query_embedding, k)
        
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx >= 0 and idx < len(self.candidate_ids):
                candidate_id = self.candidate_ids[idx]
                # Convert inner product to similarity (already normalized, so this is cosine similarity)
                similarity = float(dist)
                results.append((candidate_id, similarity))
        
        return results
    
    def search_jobs_for_candidate(
        self,
        candidate_data: Dict,
        top_k: int = 50
    ) -> List[Tuple[int, float]]:
        """
        Search for jobs matching a candidate.
        
        Args:
            candidate_data: Dictionary with candidate information
            top_k: Number of results to return
            
        Returns:
            List of (job_id, similarity_score) tuples
        """
        if self.job_index.ntotal == 0:
            return []
        
        # Create candidate embedding
        text = self.create_candidate_text(candidate_data)
        query_embedding = self.create_embedding(text).reshape(1, -1)
        
        # Search
        k = min(top_k, self.job_index.ntotal)
        distances, indices = self.job_index.search(query_embedding, k)
        
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx >= 0 and idx < len(self.job_ids):
                job_id = self.job_ids[idx]
                similarity = float(dist)
                results.append((job_id, similarity))
        
        return results
    
    def compute_similarity(self, embedding1: bytes, embedding2: bytes) -> float:
        """
        Compute cosine similarity between two embeddings.
        
        Args:
            embedding1: First embedding as bytes
            embedding2: Second embedding as bytes
            
        Returns:
            Cosine similarity score (0-1)
        """
        vec1 = np.frombuffer(embedding1, dtype='float32')
        vec2 = np.frombuffer(embedding2, dtype='float32')
        
        # Already normalized, so dot product = cosine similarity
        return float(np.dot(vec1, vec2))


# Singleton instance
_embedder = None


def get_embedder() -> Embedder:
    """Get or create the embedder singleton."""
    global _embedder
    if _embedder is None:
        _embedder = Embedder()
    return _embedder
