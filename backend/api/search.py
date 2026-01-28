from fastapi import APIRouter, HTTPException, Depends
from typing import Optional
import logging

from models.search import (
    KeywordSearchRequest,
    SemanticSearchRequest,
    HybridSearchRequest,
    SearchResponse
)
from services.search_service import SearchService

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()

# Global search service instance (will be set in main.py)
search_service: Optional[SearchService] = None


def get_search_service():
    """Dependency to get search service"""
    if search_service is None:
        raise HTTPException(
            status_code=503,
            detail="Search service not initialized"
        )
    return search_service


@router.post("/search/keyword", response_model=SearchResponse, tags=["Search"])
async def keyword_search(
    request: KeywordSearchRequest,
    service: SearchService = Depends(get_search_service)
):
    """
    Perform keyword-based search using BM25 algorithm via Elasticsearch.
    
    **Features:**
    - BM25 ranking algorithm
    - Multi-field search (case_summary, judgment_summary, case_title, etc.)
    - Highlighting of matched terms
    - Advanced filtering
    - Pagination support
    
    **Example Query:**
    ```json
    {
        "query": "Article 21 custodial violence",
        "filters": {
            "category": "Criminal",
            "year_from": 2010,
            "year_to": 2020
        },
        "page": 1,
        "page_size": 20
    }
    ```
    """
    try:
        logger.info(f"Keyword search request: query='{request.query}', page={request.page}")
        
        # Convert filters to dict
        filters = request.filters.model_dump() if request.filters else {}
        
        # Perform search
        results = service.keyword_search(
            query=request.query,
            filters=filters,
            page=request.page,
            page_size=request.page_size
        )
        
        return results
        
    except Exception as e:
        logger.error(f"Error in keyword search endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search error: {str(e)}"
        )


@router.post("/search/semantic", response_model=SearchResponse, tags=["Search"])
async def semantic_search(
    request: SemanticSearchRequest,
    service: SearchService = Depends(get_search_service)
):
    """
    Perform semantic search using Legal-BERT embeddings and vector similarity.
    
    **Features:**
    - Legal-BERT embeddings (768 dimensions)
    - Cosine similarity ranking
    - Natural language understanding
    - Context-aware search
    - Advanced filtering
    
    **Example Query:**
    ```json
    {
        "description": "Appeal challenging conviction under Section 302 IPC with self-defence claim and questions about burden of proof",
        "filters": {
            "category": "Criminal",
            "articles": ["Article 21"]
        },
        "top_k": 20
    }
    ```
    """
    try:
        logger.info(f"Semantic search request: description='{request.description[:50]}...', top_k={request.top_k}")
        
        # Convert filters to dict
        filters = request.filters.model_dump() if request.filters else {}
        
        # Perform search
        results = service.semantic_search(
            query_text=request.description,
            filters=filters,
            top_k=request.top_k
        )
        
        return results
        
    except Exception as e:
        logger.error(f"Error in semantic search endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search error: {str(e)}"
        )


@router.post("/search/hybrid", response_model=SearchResponse, tags=["Search"])
async def hybrid_search(
    request: HybridSearchRequest,
    service: SearchService = Depends(get_search_service)
):
    """
    Perform hybrid search combining keyword (BM25) and semantic (Legal-BERT) approaches.
    
    **Features:**
    - Combines BM25 and semantic similarity
    - Weighted scoring (40% keyword + 60% semantic)
    - Best of both approaches
    - Advanced filtering
    
    **Score Calculation:**
    - Normalize BM25 scores to 0-1 range
    - Normalize semantic scores to 0-1 range
    - Combined score = (0.4 × keyword_score) + (0.6 × semantic_score)
    
    **Example Query:**
    ```json
    {
        "query": "Article 21 privacy fundamental rights",
        "filters": {
            "category": "Constitutional",
            "year_from": 2015
        },
        "top_k": 20
    }
    ```
    """
    try:
        logger.info(f"Hybrid search request: query='{request.query}', top_k={request.top_k}")
        
        # Convert filters to dict
        filters = request.filters.model_dump() if request.filters else {}
        
        # Perform search
        results = service.hybrid_search(
            query=request.query,
            filters=filters,
            top_k=request.top_k
        )
        
        return results
        
    except Exception as e:
        logger.error(f"Error in hybrid search endpoint: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Search error: {str(e)}"
        )


@router.get("/search/health", tags=["Search"])
async def search_health():
    """Health check for search service"""
    try:
        service = get_search_service()
        embedding_loaded = service.embedding_service.is_loaded
        
        return {
            "status": "healthy",
            "embedding_service": {
                "loaded": embedding_loaded,
                "model": "nlpaueb/legal-bert-base-uncased",
                "device": service.embedding_service.device,
                "dimension": service.embedding_service.embedding_dimension
            }
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }
