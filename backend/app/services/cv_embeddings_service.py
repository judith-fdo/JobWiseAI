# FAISS integration for CV embeddings storage and retrieval
import os
import pickle
import numpy as np
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import faiss

class CVEmbeddingsService:
    """
    Service for storing and retrieving CV embeddings using FAISS.
    """
    
    def __init__(self, index_path: str = "data/processed/cv_embeddings.index", 
                 metadata_path: str = "data/processed/cv_metadata.pkl"):
        """
        Initialize FAISS CV embeddings service.
        
        Args:
            index_path: Path to store FAISS index
            metadata_path: Path to store CV metadata
        """
        self.index_path = Path(index_path)
        self.metadata_path = Path(metadata_path)
        
        # Initialize FAISS index and metadata
        self.index = None
        self.cv_metadata = {}  # Maps CV IDs to metadata
        self.id_to_index = {}  # Maps CV IDs to FAISS indices
        self.index_to_id = {}  # Maps FAISS indices to CV IDs
        self._initialized = False
    
    def _ensure_initialized(self):
        """Lazy initialization - only load data when first needed"""
        if not self._initialized:
            # Create directories if they don't exist
            self.index_path.parent.mkdir(parents=True, exist_ok=True)
            self.metadata_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Load existing data
            self.load_index()
            self.load_metadata()
            self._initialized = True
    
    def load_index(self):
        """Load FAISS index from disk."""
        if self.index_path.exists():
            try:
                self.index = faiss.read_index(str(self.index_path))
                print(f"Loaded FAISS index with {self.index.ntotal} vectors")
            except Exception as e:
                print(f"Error loading FAISS index: {e}")
                self.index = None
    
    def load_metadata(self):
        """Load CV metadata from disk."""
        if self.metadata_path.exists():
            try:
                with open(self.metadata_path, 'rb') as f:
                    data = pickle.load(f)
                    self.cv_metadata = data.get('cv_metadata', {})
                    self.id_to_index = data.get('id_to_index', {})
                    self.index_to_id = data.get('index_to_id', {})
                print(f"Loaded metadata for {len(self.cv_metadata)} CVs")
            except Exception as e:
                print(f"Error loading metadata: {e}")
                self.cv_metadata = {}
                self.id_to_index = {}
                self.index_to_id = {}
    
    def save_index(self):
        """Save FAISS index to disk."""
        if self.index is not None:
            try:
                faiss.write_index(self.index, str(self.index_path))
                print(f"Saved FAISS index with {self.index.ntotal} vectors")
            except Exception as e:
                print(f"Error saving FAISS index: {e}")
    
    def save_metadata(self):
        """Save CV metadata to disk."""
        try:
            data = {
                'cv_metadata': self.cv_metadata,
                'id_to_index': self.id_to_index,
                'index_to_id': self.index_to_id
            }
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(data, f)
            print(f"Saved metadata for {len(self.cv_metadata)} CVs")
        except Exception as e:
            print(f"Error saving metadata: {e}")
    
    def add_cv_embedding(self, cv_id: str, embeddings: np.ndarray, metadata: Dict):
        """
        Add a CV embedding to the FAISS index.
        
        Args:
            cv_id: Unique CV identifier
            embeddings: CV embeddings vector
            metadata: CV metadata (skills, experience, etc.)
        """
        self._ensure_initialized()
        # Ensure embeddings are 2D
        if embeddings.ndim == 1:
            embeddings = embeddings.reshape(1, -1)
        
        # Initialize FAISS index if it doesn't exist
        if self.index is None:
            dimension = embeddings.shape[1]
            self.index = faiss.IndexFlatIP(dimension)  # Inner product (cosine similarity)
            print(f"Created new FAISS index with dimension {dimension}")
        
        # Add to FAISS index
        current_index = self.index.ntotal
        self.index.add(embeddings)
        
        # Update mappings
        self.id_to_index[cv_id] = current_index
        self.index_to_id[current_index] = cv_id
        
        # Store metadata
        self.cv_metadata[cv_id] = {
            **metadata,
            'index_position': current_index,
            'embedding_shape': embeddings.shape
        }
        
        # Save to disk
        self.save_index()
        self.save_metadata()
        
        print(f"Added CV {cv_id} to FAISS index at position {current_index}")
    
    def search_similar_cvs(self, query_embeddings: np.ndarray, k: int = 5) -> List[Tuple[str, float, Dict]]:
        """
        Search for similar CVs based on embeddings.
        
        Args:
            query_embeddings: Query embeddings vector
            k: Number of similar CVs to return
        
        Returns:
            List of tuples: (cv_id, similarity_score, metadata)
        """
        self._ensure_initialized()
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # Ensure query embeddings are 2D
        if query_embeddings.ndim == 1:
            query_embeddings = query_embeddings.reshape(1, -1)
        
        # Search FAISS index
        scores, indices = self.index.search(query_embeddings, min(k, self.index.ntotal))
        
        results = []
        for score, idx in zip(scores[0], indices[0]):
            if idx in self.index_to_id:
                cv_id = self.index_to_id[idx]
                metadata = self.cv_metadata.get(cv_id, {})
                results.append((cv_id, float(score), metadata))
        
        return results
    
    def search_similar_cvs_in_chat(self, chat_id: str, embeddings: np.ndarray = None, 
                                  cv_id: str = None, k: int = 5) -> List[Tuple[str, float, Dict]]:
        """
        Search for similar CVs within a specific chat session.
        
        Args:
            chat_id: Chat session ID to search within
            embeddings: Query embeddings vector (if provided)
            cv_id: Specific CV ID to find similarities for (if provided)
            k: Number of similar CVs to return
        
        Returns:
            List of tuples: (cv_id, similarity_score, metadata) within the chat
        """
        if self.index is None or self.index.ntotal == 0:
            return []
        
        # If cv_id is provided, get its embeddings
        if cv_id and not embeddings:
            if cv_id in self.id_to_index:
                idx = self.id_to_index[cv_id]
                # Note: FAISS doesn't have a direct way to retrieve embeddings
                # This is a limitation. In production, you'd store embeddings separately
                print(f"Warning: Cannot retrieve embeddings for CV {cv_id}")
                return []
        
        if embeddings is None:
            return []
        
        # Get all similar CVs first
        all_similar = self.search_similar_cvs(embeddings, k * 3)  # Get more to filter
        
        # Filter by chat_id
        chat_specific_results = []
        for cv_id_result, score, metadata in all_similar:
            if cv_id_result.startswith(f"{chat_id}_"):
                chat_specific_results.append((cv_id_result, score, metadata))
                if len(chat_specific_results) >= k:
                    break
        
        return chat_specific_results
    
    def get_cv_by_id(self, cv_id: str) -> Optional[Dict]:
        """
        Get CV metadata by ID.
        
        Args:
            cv_id: CV identifier
        
        Returns:
            CV metadata or None if not found
        """
        self._ensure_initialized()
        return self.cv_metadata.get(cv_id)
    
    def remove_cv(self, cv_id: str) -> bool:
        """
        Remove a CV from the index (note: FAISS doesn't support direct removal,
        so this marks it as deleted in metadata).
        
        Args:
            cv_id: CV identifier to remove
        
        Returns:
            True if removed, False if not found
        """
        if cv_id not in self.cv_metadata:
            return False
        
        # Mark as deleted in metadata
        self.cv_metadata[cv_id]['deleted'] = True
        self.save_metadata()
        
        print(f"Marked CV {cv_id} as deleted")
        return True
    
    def get_stats(self) -> Dict:
        """
        Get statistics about the CV embeddings index.
        
        Returns:
            Dictionary with statistics
        """
        self._ensure_initialized()
        active_cvs = sum(1 for metadata in self.cv_metadata.values() 
                        if not metadata.get('deleted', False))
        
        return {
            'total_cvs': len(self.cv_metadata),
            'active_cvs': active_cvs,
            'deleted_cvs': len(self.cv_metadata) - active_cvs,
            'faiss_index_size': self.index.ntotal if self.index else 0,
            'index_dimension': self.index.d if self.index else 0
        }
    
    def rebuild_index(self):
        """
        Rebuild the FAISS index from scratch (useful for cleanup).
        This removes all deleted entries.
        """
        if not self.cv_metadata:
            return
        
        # Collect active CVs and their embeddings
        active_cvs = []
        for cv_id, metadata in self.cv_metadata.items():
            if not metadata.get('deleted', False):
                active_cvs.append((cv_id, metadata))
        
        if not active_cvs:
            self.index = None
            self.id_to_index = {}
            self.index_to_id = {}
            self.cv_metadata = {}
            self.save_index()
            self.save_metadata()
            return
        
        # Note: This is a simplified rebuild. In practice, you'd need to
        # store embeddings separately or regenerate them.
        print(f"Index rebuild would process {len(active_cvs)} active CVs")
        print("Note: Actual rebuild requires stored embeddings or regeneration")