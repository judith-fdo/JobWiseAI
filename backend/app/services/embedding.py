# Hugging Face embeddings logic
import os
import numpy as np
from typing import List, Dict, Any, Union
from pathlib import Path
import pickle

# Import the sentence-transformers library
from sentence_transformers import SentenceTransformer

# Constants
CACHE_DIR = Path("../data/processed/embeddings_cache")
DEFAULT_MODEL_NAME = "all-MiniLM-L6-v2"  # A good balance of speed and quality

class EmbeddingService:
    """
    Service for creating embeddings from text using Hugging Face's sentence-transformers.
    
    This service handles:
    1. Loading and caching the embedding model
    2. Converting job descriptions to embeddings
    3. Converting search queries to embeddings
    4. Optionally caching embeddings to avoid recomputation
    """
    
    def __init__(self, model_name: str = DEFAULT_MODEL_NAME):
        """
        Initialize the embedding service.
        
        Args:
            model_name: Name of the sentence-transformers model to use
        """
        self.model_name = model_name
        self.model = None
        self._embedding_dimension = None
        
        # Ensure cache directory exists
        CACHE_DIR.mkdir(parents=True, exist_ok=True)
        
    @property
    def embedding_dimension(self) -> int:
        """Get the dimension of the embeddings produced by the model."""
        if self._embedding_dimension is None:
            self._load_model()
            # Create an embedding for a simple text to get dimensions
            sample_embedding = self.model.encode("sample text")
            self._embedding_dimension = len(sample_embedding)
        return self._embedding_dimension
    
    def _load_model(self):
        """Load the embedding model if it's not already loaded."""
        if self.model is None:
            print(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            print(f"Model loaded successfully")
    
    def get_embedding(self, text: str) -> np.ndarray:
        """
        Get the embedding for a single text.
        
        Args:
            text: Text to embed
            
        Returns:
            Numpy array of shape (embedding_dimension,)
        """
        self._load_model()
        return self.model.encode(text)
    
    def get_embeddings(self, texts: List[str], batch_size: int = 32) -> np.ndarray:
        """
        Get embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            
        Returns:
            Numpy array of shape (len(texts), embedding_dimension)
        """
        self._load_model()
        return self.model.encode(texts, batch_size=batch_size)
    
    def get_job_embedding(self, job: Dict[str, Any]) -> np.ndarray:
        """
        Get the embedding for a job, combining title, description, and other fields.
        
        Args:
            job: Dictionary containing job data
            
        Returns:
            Numpy array of shape (embedding_dimension,)
        """
        # Combine relevant fields for better semantic representation
        text_parts = []
        
        if "title" in job:
            text_parts.append(f"Job Title: {job['title']}")
            
        if "description" in job:
            # Truncate very long descriptions to keep embeddings focused on most important content
            desc = job["description"]
            if len(desc) > 2000:  # Arbitrary limit to avoid very long texts
                desc = desc[:2000]
            text_parts.append(f"Description: {desc}")
            
        if "company" in job:
            text_parts.append(f"Company: {job['company']}")
            
        if "skills" in job and job["skills"]:
            if isinstance(job["skills"], list):
                skills = ", ".join(job["skills"])
                text_parts.append(f"Skills: {skills}")
                
        combined_text = " ".join(text_parts)
        return self.get_embedding(combined_text)

# Singleton instance
embedding_service = EmbeddingService()

def get_embedding_service() -> EmbeddingService:
    """Get the embedding service instance."""
    return embedding_service
