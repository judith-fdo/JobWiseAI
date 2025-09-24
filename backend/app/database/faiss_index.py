# FAISS vector index logic
import os
import numpy as np
from typing import List, Dict, Tuple, Any, Optional
import pickle
import json
from pathlib import Path

# Try to import faiss-cpu as faiss
try:
    import faiss
except ImportError:
    try:
        import faiss_cpu as faiss
    except ImportError:
        raise ImportError(
            "Could not import faiss or faiss-cpu. Please install with: pip install faiss-cpu"
        )

# Constants
INDEX_FOLDER = Path("../data/processed/faiss")
INDEX_PATH = INDEX_FOLDER / "job_embeddings.faiss"
ID_MAPPING_PATH = INDEX_FOLDER / "job_id_mapping.pickle"

# Vector dimensionality depends on the embedding model (Sentence BERT usually outputs 384 or 768 dims)
EMBEDDING_DIM = 384  # Default for many sentence-transformers models

class FaissIndex:
    """
    Class to manage FAISS vector index for semantic search of job listings.
    FAISS allows us to efficiently search for similar vectors in a high-dimensional space.
    """
    def __init__(self):
        self.index = None
        self.id_to_job_id = {}  # Maps FAISS internal IDs to our job IDs
        
    def create_index(self):
        """Create a new FAISS index."""
        # We use IndexFlatL2 for exact nearest neighbor search with L2 (Euclidean) distance
        # For larger datasets, consider using approximate methods like IndexIVFFlat
        self.index = faiss.IndexFlatL2(EMBEDDING_DIM)
        print(f"Created FAISS index with {EMBEDDING_DIM} dimensions")
        return self
        
    def load_index(self):
        """Load the index from disk if it exists."""
        try:
            if INDEX_PATH.exists() and ID_MAPPING_PATH.exists():
                self.index = faiss.read_index(str(INDEX_PATH))
                with open(ID_MAPPING_PATH, 'rb') as f:
                    self.id_to_job_id = pickle.load(f)
                print(f"Loaded FAISS index with {self.index.ntotal} vectors")
                return True
            else:
                print("No existing index found, creating a new one")
                self.create_index()
                return False
        except Exception as e:
            print(f"Error loading index: {e}")
            self.create_index()
            return False
            
    def save_index(self):
        """Save the index to disk."""
        try:
            # Create directory if it doesn't exist
            INDEX_FOLDER.mkdir(parents=True, exist_ok=True)
            
            # Save FAISS index
            faiss.write_index(self.index, str(INDEX_PATH))
            
            # Save ID mapping
            with open(ID_MAPPING_PATH, 'wb') as f:
                pickle.dump(self.id_to_job_id, f)
                
            print(f"Saved FAISS index with {self.index.ntotal} vectors")
            return True
        except Exception as e:
            print(f"Error saving index: {e}")
            return False
            
    def add_vectors(self, job_ids: List[str], embeddings: np.ndarray):
        """
        Add vectors to the index.
        
        Args:
            job_ids: List of job IDs corresponding to the embeddings
            embeddings: numpy array of shape (n, EMBEDDING_DIM) with embeddings
        """
        # Make sure embeddings is a numpy array with float32 type
        embeddings = np.array(embeddings).astype('float32')
        
        # Get the starting index
        start_idx = self.index.ntotal
        
        # Add vectors to the index
        self.index.add(embeddings)
        
        # Update the ID mapping
        for i, job_id in enumerate(job_ids):
            self.id_to_job_id[start_idx + i] = job_id
            
        print(f"Added {len(job_ids)} vectors to index, total: {self.index.ntotal}")
        
    def search(self, query_embedding: np.ndarray, k: int = 10) -> List[Tuple[str, float]]:
        """
        Search for similar vectors in the index.
        
        Args:
            query_embedding: Vector to search for, shape (EMBEDDING_DIM,)
            k: Number of nearest neighbors to return
            
        Returns:
            List of (job_id, distance) tuples
        """
        if self.index.ntotal == 0:
            return []
            
        # Make sure the query is a 2D array with shape (1, EMBEDDING_DIM)
        query_embedding = np.array(query_embedding).astype('float32').reshape(1, -1)
        
        # Search the index
        distances, indices = self.index.search(query_embedding, k)
        
        # Convert internal indices to job IDs
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1 and idx in self.id_to_job_id:  # -1 means no match found
                results.append((self.id_to_job_id[idx], float(distances[0][i])))
                
        return results
        
# Create a singleton instance
faiss_index = FaissIndex()

def get_index():
    """Get the FAISS index, loading it if necessary."""
    if faiss_index.index is None:
        faiss_index.load_index()
    return faiss_index
