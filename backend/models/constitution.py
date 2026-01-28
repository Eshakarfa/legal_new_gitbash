from pydantic import BaseModel, Field
from typing import Optional, List


# ========== Response Models ==========

class PartSummary(BaseModel):
    """Summary of a Part of the Constitution"""
    part_number: str = Field(..., description="Part number (e.g., 'Part III')")
    part_title: str = Field(..., description="Title of the Part")
    articles_count: int = Field(..., description="Number of articles in this Part")
    article_range: str = Field(..., description="Range of articles (e.g., 'Articles 12-35')")
    
    class Config:
        json_schema_extra = {
            "example": {
                "part_number": "Part III",
                "part_title": "Fundamental Rights",
                "articles_count": 35,
                "article_range": "Articles 12-35"
            }
        }


class ArticleListItem(BaseModel):
    """Article information for list view"""
    article_id: str = Field(..., description="Unique article identifier")
    article_number: str = Field(..., description="Article number (e.g., 'Article 21')")
    article_title: str = Field(..., description="Title of the article")
    article_snippet: str = Field(..., description="First 200 characters of article text")
    part_number: str = Field(..., description="Part number this article belongs to")
    
    class Config:
        json_schema_extra = {
            "example": {
                "article_id": "ART_21",
                "article_number": "Article 21",
                "article_title": "Protection of life and personal liberty",
                "article_snippet": "No person shall be deprived of his life or personal liberty except according to procedure...",
                "part_number": "Part III"
            }
        }


class ArticleDetail(BaseModel):
    """Complete article information"""
    article_id: str = Field(..., description="Unique article identifier")
    article_number: str = Field(..., description="Article number (e.g., 'Article 21')")
    article_title: str = Field(..., description="Title of the article")
    article_text: str = Field(..., description="Full text of the article")
    part_number: str = Field(..., description="Part number this article belongs to")
    part_title: str = Field(..., description="Title of the Part")
    cases_count: int = Field(default=0, description="Number of cases citing this article")
    prev_article: Optional[str] = Field(None, description="Previous article number")
    next_article: Optional[str] = Field(None, description="Next article number")
    
    class Config:
        json_schema_extra = {
            "example": {
                "article_id": "ART_21",
                "article_number": "Article 21",
                "article_title": "Protection of life and personal liberty",
                "article_text": "No person shall be deprived of his life or personal liberty except according to procedure established by law.",
                "part_number": "Part III",
                "part_title": "Fundamental Rights",
                "cases_count": 45,
                "prev_article": "Article 20",
                "next_article": "Article 22"
            }
        }


class ConstitutionSearchRequest(BaseModel):
    """Request model for Constitution search"""
    query: str = Field(..., description="Search query")
    part_filter: Optional[str] = Field(None, description="Filter by Part number (e.g., 'Part III')")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "equality",
                "part_filter": "Part III"
            }
        }


class ConstitutionSearchResult(BaseModel):
    """Single search result for Constitution search"""
    article_number: str = Field(..., description="Article number")
    article_title: str = Field(..., description="Article title")
    snippet: str = Field(..., description="Relevant snippet with highlighted terms")
    part_number: str = Field(..., description="Part number")
    score: float = Field(..., description="Relevance score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "article_number": "Article 14",
                "article_title": "Equality before law",
                "snippet": "The State shall not deny to any person equality before the law...",
                "part_number": "Part III",
                "score": 0.95
            }
        }


class MostCitedArticle(BaseModel):
    """Article with case count"""
    article: str = Field(..., description="Article number")
    cases_count: int = Field(..., description="Number of cases citing this article")


class ConstitutionStats(BaseModel):
    """Statistics about the Constitution"""
    total_articles: int = Field(..., description="Total number of articles")
    total_parts: int = Field(..., description="Total number of Parts")
    total_schedules: int = Field(..., description="Total number of Schedules")
    most_cited_articles: List[MostCitedArticle] = Field(default_factory=list, description="Most cited articles")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total_articles": 395,
                "total_parts": 22,
                "total_schedules": 12,
                "most_cited_articles": [
                    {"article": "Article 21", "cases_count": 45},
                    {"article": "Article 14", "cases_count": 38}
                ]
            }
        }


class PartsListResponse(BaseModel):
    """Response containing list of Parts"""
    total: int = Field(..., description="Total number of Parts")
    parts: List[PartSummary] = Field(default_factory=list, description="List of Parts")


class ArticlesListResponse(BaseModel):
    """Response containing list of articles"""
    total: int = Field(..., description="Total number of articles")
    part_number: str = Field(..., description="Part number these articles belong to")
    part_title: str = Field(..., description="Title of the Part")
    articles: List[ArticleListItem] = Field(default_factory=list, description="List of articles")


class SearchResultsResponse(BaseModel):
    """Response containing search results"""
    query: str = Field(..., description="Search query used")
    total: int = Field(..., description="Total number of results")
    results: List[ConstitutionSearchResult] = Field(default_factory=list, description="Search results")
