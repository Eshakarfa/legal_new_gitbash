from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date

# ========== Request Models ==========

class SearchFilters(BaseModel):
    """Filters for search queries"""
    category: Optional[str] = Field(None, description="Case category (e.g., Criminal, Civil)")
    year_from: Optional[int] = Field(None, description="Start year filter")
    year_to: Optional[int] = Field(None, description="End year filter")
    decision_outcome: Optional[str] = Field(None, description="Decision outcome (e.g., appeal_allowed)")
    articles: Optional[List[str]] = Field(None, description="List of Constitution articles (e.g., ['Article 21'])")
    sections: Optional[List[str]] = Field(None, description="List of IPC/other sections (e.g., ['Section 302 IPC'])")


class KeywordSearchRequest(BaseModel):
    """Request model for keyword search"""
    query: str = Field(..., description="Search query string", min_length=1)
    filters: Optional[SearchFilters] = Field(None, description="Optional search filters")
    page: int = Field(1, ge=1, description="Page number (1-indexed)")
    page_size: int = Field(20, ge=1, le=100, description="Results per page (max 100)")


class SemanticSearchRequest(BaseModel):
    """Request model for semantic search"""
    description: str = Field(..., description="Natural language case description", min_length=1)
    filters: Optional[SearchFilters] = Field(None, description="Optional search filters")
    top_k: int = Field(20, ge=1, le=100, description="Number of results to return (max 100)")


class HybridSearchRequest(BaseModel):
    """Request model for hybrid search"""
    query: str = Field(..., description="Search query", min_length=1)
    filters: Optional[SearchFilters] = Field(None, description="Optional search filters")
    top_k: int = Field(20, ge=1, le=100, description="Number of results to return (max 100)")


# ========== Response Models ==========

class CaseSearchResult(BaseModel):
    """Individual case result"""
    case_id: str = Field(..., description="Unique case identifier")
    case_title: str = Field(..., description="Case title")
    case_number: str = Field(..., description="Case number")
    date_of_judgment: str = Field(..., description="Date of judgment")
    category: str = Field(..., description="Case category")
    decision_outcome: str = Field(..., description="Decision outcome")
    snippet: Optional[str] = Field(None, description="Highlighted snippet or summary")
    articles_mentioned: List[str] = Field(default_factory=list, description="Constitution articles mentioned")
    sections_mentioned: List[str] = Field(default_factory=list, description="Sections mentioned")
    score: float = Field(..., description="Relevance score")
    
    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "SC_2015_1234",
                "case_title": "X vs State of Y",
                "case_number": "Criminal Appeal No. 123 of 2015",
                "date_of_judgment": "2015-06-12",
                "category": "Criminal",
                "decision_outcome": "appeal_allowed",
                "snippet": "...Article 21 protects against <em>custodial violence</em>...",
                "articles_mentioned": ["Article 21"],
                "sections_mentioned": ["Section 302 IPC"],
                "score": 12.34
            }
        }


class SearchResponse(BaseModel):
    """Response model for all search types"""
    total: int = Field(..., description="Total number of matching results")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Results per page")
    results: List[CaseSearchResult] = Field(default_factory=list, description="List of case results")
    
    class Config:
        json_schema_extra = {
            "example": {
                "total": 145,
                "page": 1,
                "page_size": 20,
                "results": [
                    {
                        "case_id": "SC_2015_1234",
                        "case_title": "X vs State of Y",
                        "case_number": "Criminal Appeal No. 123 of 2015",
                        "date_of_judgment": "2015-06-12",
                        "category": "Criminal",
                        "decision_outcome": "appeal_allowed",
                        "snippet": "...Article 21 protects...",
                        "articles_mentioned": ["Article 21"],
                        "sections_mentioned": ["Section 302 IPC"],
                        "score": 12.34
                    }
                ]
            }
        }
