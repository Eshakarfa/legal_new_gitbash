from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging
import urllib.parse

from models.constitution import (
    PartsListResponse,
    ArticlesListResponse,
    ArticleDetail,
    ConstitutionSearchRequest,
    SearchResultsResponse,
    ConstitutionStats
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Global constitution service instance (will be injected from main.py)
constitution_service = None


@router.get("/constitution/parts", response_model=PartsListResponse)
async def get_all_parts():
    """
    Get list of all Parts in the Constitution.
    
    Returns:
        List of Parts with article counts and ranges
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        parts = constitution_service.get_all_parts()
        
        return {
            "total": len(parts),
            "parts": parts
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Parts: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/constitution/parts/{part_number}/articles", response_model=ArticlesListResponse)
async def get_articles_by_part(part_number: str):
    """
    Get all Articles in a specific Part.
    
    Args:
        part_number: Part number (e.g., "Part III" - URL encoded)
        
    Returns:
        List of articles in the Part
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        # Decode the part number from URL
        decoded_part_number = urllib.parse.unquote(part_number)
        
        articles, part_title = constitution_service.get_articles_by_part(decoded_part_number)
        
        if not articles:
            raise HTTPException(
                status_code=404,
                detail=f"No articles found for {decoded_part_number}"
            )
        
        return {
            "total": len(articles),
            "part_number": decoded_part_number,
            "part_title": part_title,
            "articles": articles
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching articles for part {part_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/constitution/articles/{article_number}", response_model=ArticleDetail)
async def get_article_by_number(article_number: str):
    """
    Get complete details of a specific Article.
    
    Args:
        article_number: Article number (e.g., "Article 21" - URL encoded)
        
    Returns:
        Complete article details with case count and navigation
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        # Decode the article number from URL
        decoded_article_number = urllib.parse.unquote(article_number)
        
        article = constitution_service.get_article_by_number(decoded_article_number)
        
        if not article:
            raise HTTPException(
                status_code=404,
                detail=f"Article not found: {decoded_article_number}"
            )
        
        return article
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching article {article_number}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/constitution/preamble", response_model=ArticleDetail)
async def get_preamble():
    """
    Get the Preamble text.
    
    Returns:
        Preamble data
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        preamble = constitution_service.get_preamble()
        
        if not preamble:
            raise HTTPException(status_code=404, detail="Preamble not found")
        
        return preamble
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Preamble: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/constitution/schedules")
async def get_schedules():
    """
    Get all Schedules.
    
    Returns:
        List of schedules
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        schedules = constitution_service.get_schedules()
        
        return {
            "total": len(schedules),
            "schedules": schedules
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching Schedules: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/constitution/search", response_model=SearchResultsResponse)
async def search_constitution(request: ConstitutionSearchRequest):
    """
    Search within Constitution text.
    
    Args:
        request: Search request with query and optional part filter
        
    Returns:
        List of matching articles with snippets
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        results = constitution_service.search_constitution(
            query=request.query,
            part_filter=request.part_filter
        )
        
        return {
            "query": request.query,
            "total": len(results),
            "results": results
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching constitution: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/constitution/stats", response_model=ConstitutionStats)
async def get_constitution_stats():
    """
    Get Constitution statistics and overview.
    
    Returns:
        Statistics including article counts and most cited articles
    """
    try:
        if not constitution_service:
            raise HTTPException(status_code=503, detail="Constitution service not available")
        
        stats = constitution_service.get_constitution_statistics()
        
        return stats
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching constitution statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
