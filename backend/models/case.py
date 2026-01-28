from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# ========== Response Models ==========

class CaseDetailResponse(BaseModel):
    """Detailed case information response"""
    case_id: str = Field(..., description="Unique case identifier")
    case_title: str = Field(..., description="Case title")
    case_number: str = Field(..., description="Case number")
    date_of_judgment: Optional[str] = Field(default="", description="Date of judgment")
    bench_judges: List[str] = Field(default_factory=list, description="List of judges")
    bench_size: int = Field(..., description="Number of judges on bench")
    case_type: str = Field(..., description="Type of case")
    category: str = Field(..., description="Case category")
    indian_kanoon_url: str = Field(..., description="External URL to full judgment")
    citations: List[str] = Field(default_factory=list, description="Case citations")
    case_summary: str = Field(..., description="Summary of case facts and issues")
    judgment_summary: str = Field(..., description="Summary of judgment and holding")
    articles_mentioned: List[str] = Field(default_factory=list, description="Constitution articles mentioned")
    sections_mentioned: List[str] = Field(default_factory=list, description="Sections mentioned")
    acts_mentioned: List[str] = Field(default_factory=list, description="Acts mentioned")
    decision_outcome: str = Field(..., description="Decision outcome")
    year: int = Field(..., description="Year of judgment")
    
    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "SC_2017_4161",
                "case_title": "X vs State of Y",
                "case_number": "Criminal Appeal No. 123 of 2017",
                "date_of_judgment": "2017-06-12",
                "bench_judges": ["Justice A", "Justice B"],
                "bench_size": 2,
                "case_type": "Criminal Appeal",
                "category": "Criminal",
                "indian_kanoon_url": "https://indiankanoon.org/doc/123456/",
                "citations": ["2017 SCR 1"],
                "case_summary": "Brief summary of the case...",
                "judgment_summary": "Brief summary of judgment...",
                "articles_mentioned": ["Article 21", "Article 14"],
                "sections_mentioned": ["Section 302 IPC"],
                "acts_mentioned": ["Indian Penal Code, 1860"],
                "decision_outcome": "appeal_allowed",
                "year": 2017
            }
        }


class RelatedCaseResult(BaseModel):
    """Simplified case information for related cases"""
    case_id: str = Field(..., description="Unique case identifier")
    case_title: str = Field(..., description="Case title")
    case_number: str = Field(..., description="Case number")
    date_of_judgment: str = Field(..., description="Date of judgment")
    category: str = Field(..., description="Case category")
    decision_outcome: str = Field(..., description="Decision outcome")
    snippet: str = Field(..., description="Brief snippet from case summary")
    articles_mentioned: List[str] = Field(default_factory=list, description="Articles mentioned")
    sections_mentioned: List[str] = Field(default_factory=list, description="Sections mentioned")
    similarity_score: float = Field(..., description="Similarity score (0-1)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "SC_2015_1234",
                "case_title": "A vs B",
                "case_number": "Criminal Appeal No. 456 of 2015",
                "date_of_judgment": "2015-03-15",
                "category": "Criminal",
                "decision_outcome": "appeal_dismissed",
                "snippet": "The court held that...",
                "articles_mentioned": ["Article 21"],
                "sections_mentioned": ["Section 302 IPC"],
                "similarity_score": 0.85
            }
        }


class RelatedCasesResponse(BaseModel):
    """Response containing related cases"""
    case_id: str = Field(..., description="Original case ID")
    total: int = Field(..., description="Total number of related cases found")
    related_cases: List[RelatedCaseResult] = Field(default_factory=list, description="List of related cases")
    
    class Config:
        json_schema_extra = {
            "example": {
                "case_id": "SC_2017_4161",
                "total": 10,
                "related_cases": []
            }
        }


class ProvisionCasesResponse(BaseModel):
    """Response for cases filtered by provision"""
    provision: str = Field(..., description="Provision value (e.g., 'Article 21')")
    provision_type: str = Field(..., description="Type: 'article' or 'section'")
    total: int = Field(..., description="Total number of cases")
    page: int = Field(..., description="Current page number")
    page_size: int = Field(..., description="Results per page")
    cases: List[dict] = Field(default_factory=list, description="List of cases")
    
    class Config:
        json_schema_extra = {
            "example": {
                "provision": "Article 21",
                "provision_type": "article",
                "total": 45,
                "page": 1,
                "page_size": 20,
                "cases": []
            }
        }


class ArticleWithCount(BaseModel):
    """Article with case count"""
    article: str = Field(..., description="Article name")
    case_count: int = Field(..., description="Number of cases mentioning this article")


class SectionWithCount(BaseModel):
    """Section with case count"""
    section: str = Field(..., description="Section name")
    case_count: int = Field(..., description="Number of cases mentioning this section")


class ArticlesListResponse(BaseModel):
    """Response containing all articles with counts"""
    total: int = Field(..., description="Total number of unique articles")
    articles: List[ArticleWithCount] = Field(default_factory=list, description="List of articles with counts")


class SectionsListResponse(BaseModel):
    """Response containing all sections with counts"""
    total: int = Field(..., description="Total number of unique sections")
    sections: List[SectionWithCount] = Field(default_factory=list, description="List of sections with counts")
