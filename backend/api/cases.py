from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from models.case import (
    CaseDetailResponse,
    RelatedCasesResponse,
    ProvisionCasesResponse,
    ArticlesListResponse,
    SectionsListResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Global case service instance (will be injected from main.py)
case_service = None

# ========== PROVISION LIST ENDPOINTS ==========
# Note: These must come before {case_id} routes to avoid path conflicts

@router.get("/provisions/articles", response_model=ArticlesListResponse)
async def get_all_articles():
    """
    Get a list of all unique Articles mentioned across all cases with counts.
    
    Returns:
        List of articles with case counts, sorted by frequency
    """
    try:
        if not case_service:
            raise HTTPException(status_code=503, detail="Case service not available")
        
        articles = case_service.get_all_articles_with_counts()
        
        return {
            "total": len(articles),
            "articles": articles
        }
        
    except Exception as e:
        logger.error(f"Error fetching articles: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/provisions/sections", response_model=SectionsListResponse)
async def get_all_sections():
    """
    Get a list of all unique Sections mentioned across all cases with counts.
    
    Returns:
        List of sections with case counts, sorted by frequency
    """
    try:
        if not case_service:
            raise HTTPException(status_code=503, detail="Case service not available")
        
        sections = case_service.get_all_sections_with_counts()
        
        return {
            "total": len(sections),
            "sections": sections
        }
        
    except Exception as e:
        logger.error(f"Error fetching sections: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cases/by-provision", response_model=ProvisionCasesResponse)
async def get_cases_by_provision(
    type: str = Query(..., description="Provision type: 'article' or 'section'"),
    value: str = Query(..., description="Provision value (e.g., 'Article 21', 'Section 302 IPC')"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(20, ge=1, le=100, description="Results per page (max 100)")
):
    """
    Find all cases mentioning a specific Article or Section.
    
    Args:
        type: Either "article" or "section"
        value: The specific provision (e.g., "Article 21", "Section 302 IPC")
        page: Page number (default 1)
        page_size: Results per page (default 20, max 100)
        
    Returns:
        Paginated list of cases mentioning the provision
    """
    try:
        if not case_service:
            raise HTTPException(status_code=503, detail="Case service not available")
        
        # Validate provision type
        if type not in ["article", "section"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid provision type. Must be 'article' or 'section'"
            )
        
        # Get cases by provision
        result = case_service.get_cases_by_provision(
            provision_type=type,
            provision_value=value,
            page=page,
            page_size=page_size
        )
        
        return result
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error fetching cases by provision: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== CASE DETAIL ENDPOINTS ==========

@router.get("/cases/{case_id}", response_model=CaseDetailResponse)
async def get_case_detail(case_id: str):
    """
    Retrieve detailed information about a specific case.
    
    Args:
        case_id: Unique case identifier
        
    Returns:
        Complete case details including summaries, judges, provisions, etc.
    """
    try:
        if not case_service:
            raise HTTPException(status_code=503, detail="Case service not available")
        
        case = case_service.get_case_by_id(case_id)
        
        if not case:
            raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")
        
        return case
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching case detail: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/cases/{case_id}/related", response_model=RelatedCasesResponse)
async def get_related_cases(
    case_id: str,
    top_k: int = Query(10, ge=1, le=50, description="Number of related cases to return")
):
    """
    Get similar cases for a given case using semantic similarity.
    
    Args:
        case_id: Unique case identifier
        top_k: Number of related cases to return (default 10, max 50)
        
    Returns:
        List of related cases with similarity scores
    """
    try:
        if not case_service:
            raise HTTPException(status_code=503, detail="Case service not available")
        
        # Verify the case exists
        case = case_service.get_case_by_id(case_id)
        if not case:
            raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")
        
        # Get related cases
        related = case_service.get_related_cases(case_id, top_k=top_k, exclude_self=True)
        
        return {
            "case_id": case_id,
            "total": len(related),
            "related_cases": related
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching related cases: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== CASE STATISTICS ENDPOINT ==========

@router.get("/cases/{case_id}/statistics")
async def get_case_statistics(case_id: str):
    """
    Generate basic statistics about a case.
    
    Args:
        case_id: Unique case identifier
        
    Returns:
        Statistics including provision counts and citation information
    """
    try:
        if not case_service:
            raise HTTPException(status_code=503, detail="Case service not available")
        
        # Verify the case exists
        case = case_service.get_case_by_id(case_id)
        if not case:
            raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")
        
        # Get statistics
        stats = case_service.get_case_statistics(case_id)
        
        return stats
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching case statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
