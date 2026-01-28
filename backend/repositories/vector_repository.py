import faiss
import numpy as np
import pickle
import os
from typing import List, Dict, Optional, Tuple
from config import settings
import logging

logger = logging.getLogger(__name__)

class VectorRepository:
    def __init__(self):
        self.index = None
        self.metadata = []  # Store metadata for each vector
        self.dimension = 768  # Legal-BERT embedding dimension
        self.index_path = settings.FAISS_INDEX_PATH
        self.metadata_path = f"{self.index_path}_metadata.pkl"
    
    def connect(self) -> bool:
        """Initialize FAISS index"""
        try:
            # Check if index exists and load it
            if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
                self.index = faiss.read_index(self.index_path)
                with open(self.metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                logger.info(f"Loaded existing FAISS index with {self.index.ntotal} vectors")
            else:
                # Create new index (using L2 distance)
                self.index = faiss.IndexFlatL2(self.dimension)
                self.metadata = []
                logger.info("Created new FAISS index")
            return True
        except Exception as e:
            logger.error(f"Error initializing FAISS: {e}")
            return False
    
    def save_index(self) -> bool:
        """Save FAISS index and metadata to disk"""
        try:
            # Create directory if not exists
            os.makedirs(os.path.dirname(self.index_path), exist_ok=True)
            
            # Save FAISS index
            faiss.write_index(self.index, self.index_path)
            
            # Save metadata
            with open(self.metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            logger.info(f"Saved FAISS index with {self.index.ntotal} vectors")
            return True
        except Exception as e:
            logger.error(f"Error saving FAISS index: {e}")
            return False
    
    def insert_embedding(self, case_id: str, vector: List[float], metadata: Dict) -> bool:
        """Insert a single embedding with metadata"""
        try:
            # Convert to numpy array
            vector_array = np.array([vector], dtype=np.float32)
            
            # Add to index
            self.index.add(vector_array)
            
            # Store metadata
            meta = {
                "id": case_id,
                "case_id": case_id,
                "case_title": metadata.get("case_title", ""),
                "category": metadata.get("category", ""),
                "decision_outcome": metadata.get("decision_outcome", ""),
                "year": metadata.get("year", 0)
            }
            self.metadata.append(meta)
            
            return True
        except Exception as e:
            logger.error(f"Error inserting embedding for {case_id}: {e}")
            return False
    
    def insert_embeddings_bulk(self, embeddings: List[Tuple[str, List[float], Dict]]) -> int:
        """Insert multiple embeddings in bulk"""
        try:
            vectors = []
            for case_id, vector, metadata in embeddings:
                vectors.append(vector)
                meta = {
                    "id": case_id,
                    "case_id": case_id,
                    "case_title": metadata.get("case_title", ""),
                    "category": metadata.get("category", ""),
                    "decision_outcome": metadata.get("decision_outcome", ""),
                    "year": metadata.get("year", 0)
                }
                self.metadata.append(meta)
            
            # Convert to numpy array
            vectors_array = np.array(vectors, dtype=np.float32)
            
            # Add to index
            self.index.add(vectors_array)
            
            logger.info(f"Added {len(vectors)} embeddings to FAISS index")
            return len(vectors)
        except Exception as e:
            logger.error(f"Error in bulk embedding insert: {e}")
            return 0
    
    def similarity_search(self, query_vector: List[float], top_k: int = 10, filters: Dict = {}) -> List[Dict]:
        """Find similar vectors using cosine similarity"""
        try:
            # Convert to numpy array
            query_array = np.array([query_vector], dtype=np.float32)
            
            # Search
            distances, indices = self.index.search(query_array, min(top_k * 2, self.index.ntotal))
            
            # Format results with metadata
            results = []
            for dist, idx in zip(distances[0], indices[0]):
                if idx == -1:  # Invalid index
                    continue
                
                meta = self.metadata[idx]
                
                # Apply filters
                if filters:
                    if filters.get("category") and meta["category"] != filters["category"]:
                        continue
                    if filters.get("year") and meta["year"] != filters["year"]:
                        continue
                    if filters.get("decision_outcome") and meta["decision_outcome"] != filters["decision_outcome"]:
                        continue
                
                # Convert L2 distance to similarity score
                similarity = 1 / (1 + float(dist))
                
                result = {
                    "case_id": meta["case_id"],
                    "case_title": meta["case_title"],
                    "category": meta["category"],
                    "decision_outcome": meta["decision_outcome"],
                    "year": meta["year"],
                    "similarity_score": similarity,
                    "distance": float(dist)
                }
                results.append(result)
                
                if len(results) >= top_k:
                    break
            
            return results
        except Exception as e:
            logger.error(f"Error in similarity search: {e}")
            return []
    
    def get_embedding_by_id(self, case_id: str) -> Optional[Dict]:
        """Retrieve metadata for a specific case_id"""
        try:
            for meta in self.metadata:
                if meta["case_id"] == case_id:
                    return meta
            return None
        except Exception as e:
            logger.error(f"Error retrieving embedding: {e}")
            return None
    
    def get_vector_by_id(self, case_id: str) -> Optional[List[float]]:
        """Retrieve the embedding vector for a specific case_id"""
        try:
            # Find the index of the case in metadata
            idx = None
            for i, meta in enumerate(self.metadata):
                if meta["case_id"] == case_id:
                    idx = i
                    break
            
            if idx is None:
                return None
            
            # Retrieve the vector from FAISS index
            vector = self.index.reconstruct(idx)
            return vector.tolist()
        except Exception as e:
            logger.error(f"Error retrieving vector for {case_id}: {e}")
            return None
    
    def count_embeddings(self) -> int:
        """Count total embeddings in index"""
        return self.index.ntotal if self.index else 0
    
    def disconnect(self):
        """Save index before closing"""
        self.save_index()
        logger.info("Vector repository disconnected")