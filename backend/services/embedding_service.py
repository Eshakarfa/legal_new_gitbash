import torch
import numpy as np
from transformers import AutoTokenizer, AutoModel
from typing import List, Union
import logging
from config import settings

logger = logging.getLogger(__name__)

class EmbeddingService:
    """
    Singleton service for generating Legal-BERT embeddings.
    Loads the model once and reuses it for all embedding requests.
    """
    _instance = None
    _model = None
    _tokenizer = None
    _device = None
    
    def __new__(cls):
        """Implement singleton pattern"""
        if cls._instance is None:
            cls._instance = super(EmbeddingService, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize Legal-BERT model and tokenizer"""
        try:
            logger.info("Loading Legal-BERT model...")
            
            # Determine device (GPU if available, else CPU)
            self._device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            logger.info(f"Using device: {self._device}")
            
            # Load tokenizer and model
            model_name = settings.LEGAL_BERT_MODEL
            self._tokenizer = AutoTokenizer.from_pretrained(model_name)
            self._model = AutoModel.from_pretrained(model_name)
            
            # Move model to device
            self._model.to(self._device)
            self._model.eval()  # Set to evaluation mode
            
            logger.info(f"✓ Legal-BERT model loaded successfully: {model_name}")
            
        except Exception as e:
            logger.error(f"Error loading Legal-BERT model: {e}")
            raise
    
    def _mean_pooling(self, model_output, attention_mask):
        """
        Apply mean pooling to token embeddings.
        Takes attention mask into account for correct averaging.
        """
        token_embeddings = model_output[0]  # First element contains token embeddings
        input_mask_expanded = attention_mask.unsqueeze(-1).expand(token_embeddings.size()).float()
        sum_embeddings = torch.sum(token_embeddings * input_mask_expanded, 1)
        sum_mask = torch.clamp(input_mask_expanded.sum(1), min=1e-9)
        return sum_embeddings / sum_mask
    
    def _normalize_embedding(self, embedding: np.ndarray) -> np.ndarray:
        """L2 normalize embedding for cosine similarity"""
        norm = np.linalg.norm(embedding)
        if norm == 0:
            return embedding
        return embedding / norm
    
    def encode_query(self, query_text: str) -> np.ndarray:
        """
        Encode a single query text into a 768-dimensional embedding.
        
        Args:
            query_text: Text to encode
            
        Returns:
            Normalized 768-dimensional numpy array
        """
        try:
            # Tokenize with truncation to handle long texts
            encoded_input = self._tokenizer(
                query_text,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors='pt'
            )
            
            # Move inputs to device
            encoded_input = {k: v.to(self._device) for k, v in encoded_input.items()}
            
            # Generate embeddings
            with torch.no_grad():
                model_output = self._model(**encoded_input)
            
            # Apply mean pooling
            embedding = self._mean_pooling(model_output, encoded_input['attention_mask'])
            
            # Convert to numpy and normalize
            embedding_np = embedding.cpu().numpy()[0]
            normalized_embedding = self._normalize_embedding(embedding_np)
            
            return normalized_embedding
            
        except Exception as e:
            logger.error(f"Error encoding query: {e}")
            raise
    
    def encode_batch(self, texts_list: List[str]) -> List[np.ndarray]:
        """
        Encode multiple texts in batch for efficiency.
        
        Args:
            texts_list: List of texts to encode
            
        Returns:
            List of normalized 768-dimensional numpy arrays
        """
        try:
            if not texts_list:
                return []
            
            # Tokenize batch
            encoded_input = self._tokenizer(
                texts_list,
                padding=True,
                truncation=True,
                max_length=512,
                return_tensors='pt'
            )
            
            # Move inputs to device
            encoded_input = {k: v.to(self._device) for k, v in encoded_input.items()}
            
            # Generate embeddings
            with torch.no_grad():
                model_output = self._model(**encoded_input)
            
            # Apply mean pooling
            embeddings = self._mean_pooling(model_output, encoded_input['attention_mask'])
            
            # Convert to numpy and normalize each embedding
            embeddings_np = embeddings.cpu().numpy()
            normalized_embeddings = [
                self._normalize_embedding(emb) for emb in embeddings_np
            ]
            
            return normalized_embeddings
            
        except Exception as e:
            logger.error(f"Error encoding batch: {e}")
            raise
    
    @property
    def is_loaded(self) -> bool:
        """Check if model is loaded"""
        return self._model is not None and self._tokenizer is not None
    
    @property
    def device(self) -> str:
        """Get current device"""
        return str(self._device) if self._device else "unknown"
    
    @property
    def embedding_dimension(self) -> int:
        """Get embedding dimension"""
        return 768  # Legal-BERT embedding dimension
