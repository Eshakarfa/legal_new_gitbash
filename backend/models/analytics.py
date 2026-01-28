from pydantic import BaseModel, Field
from typing import Optional, Dict, List

# ========== Analytics Filter Models ==========

class AnalyticsFilters(BaseModel):
    """Filter criteria for analytics queries"""
    category: Optional[str] = None
    year_from: Optional[int] = None
    year_to: Optional[int] = None
    case_type: Optional[str] = None
    article: Optional[str] = None
    section: Optional[str] = None
    decision_outcome: Optional[str] = None

# ========== Outcome Distribution Models ==========

class OutcomeCount(BaseModel):
    """Count and percentage for a specific outcome"""
    count: int
    percentage: float

class OutcomeDistributionResponse(BaseModel):
    """Response for outcome distribution query"""
    total_cases: int
    filters_applied: dict
    distribution: Dict[str, OutcomeCount]

# ========== Yearly Data Models ==========

class YearlyDataPoint(BaseModel):
    """Data point for a specific year"""
    year: int
    total_cases: int
    outcome_breakdown: Dict[str, int]

class YearlyDataResponse(BaseModel):
    """Response for yearly trend data"""
    filters_applied: dict
    yearly_data: List[YearlyDataPoint]

# ========== Category Statistics Models ==========

class CategoryStats(BaseModel):
    """Statistics for a specific category"""
    category: str
    total_cases: int
    outcome_distribution: Dict[str, int]
    avg_bench_size: float
    success_rate: float

class CategoryStatsResponse(BaseModel):
    """Response for category statistics"""
    filters_applied: dict
    category_stats: List[CategoryStats]

# ========== Provision Statistics Models ==========

class ProvisionStats(BaseModel):
    """Statistics for a specific provision"""
    provision: str
    cases_count: int
    success_rate: float

class YearlyProvisionCount(BaseModel):
    """Provision count for a specific year"""
    year: int
    count: int

class ProvisionDetailResponse(BaseModel):
    """Detailed response for a specific provision"""
    provision: str
    provision_type: str
    total_cases: int
    outcome_distribution: Dict[str, int]
    yearly_trend: List[YearlyProvisionCount]

class ProvisionStatsResponse(BaseModel):
    """Response for provision statistics"""
    provision_type: str
    top_provisions: List[ProvisionStats]

# ========== Bench Statistics Models ==========

class JudgeStats(BaseModel):
    """Statistics for a specific judge"""
    judge_name: str
    cases_count: int

class BenchStatsResponse(BaseModel):
    """Response for bench statistics"""
    bench_size_distribution: Dict[str, int]
    avg_bench_size: float
    most_frequent_judges: List[JudgeStats]
    bench_size_by_category: Dict[str, float]

# ========== Dashboard Summary Models ==========

class DateRange(BaseModel):
    """Date range of cases"""
    earliest: str
    latest: str

class DashboardSummaryResponse(BaseModel):
    """Summary statistics for dashboard homepage"""
    total_cases: int
    total_articles_cited: int
    total_sections_cited: int
    date_range: DateRange
    overall_outcome_distribution: Dict[str, OutcomeCount]
    most_active_year: int
    most_cited_article: str
    most_cited_section: str
    avg_bench_size: float

# ========== Prediction Models ==========

class PredictionRequest(BaseModel):
    """Request for outcome prediction"""
    category: str
    case_type: str
    bench_size: int
    articles_mentioned: List[str] = Field(default_factory=list)
    sections_mentioned: List[str] = Field(default_factory=list)
    year: Optional[int] = None

class PredictionResponse(BaseModel):
    """Response for outcome prediction"""
    prediction: Dict[str, float]
    confidence: str
    similar_cases_count: int
    model_accuracy: float
    disclaimer: str
