from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from models.analytics import (
    AnalyticsFilters,
    OutcomeDistributionResponse,
    YearlyDataResponse,
    CategoryStatsResponse,
    ProvisionStatsResponse,
    ProvisionDetailResponse,
    BenchStatsResponse,
    DashboardSummaryResponse,
    PredictionRequest,
    PredictionResponse
)

logger = logging.getLogger(__name__)

router = APIRouter()

# Global service instance (will be injected by main.py)
analytics_service = None

@router.get("/analytics/dashboard-summary", response_model=DashboardSummaryResponse)
async def get_dashboard_summary():
    """Get overview statistics for dashboard"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        result = analytics_service.get_dashboard_summary()
        return result
    
    except Exception as e:
        logger.error(f"Error in get_dashboard_summary: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/outcome-distribution", response_model=OutcomeDistributionResponse)
async def get_outcome_distribution(filters: AnalyticsFilters):
    """Get outcome distribution with filters"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        result = analytics_service.get_outcome_distribution(filters.model_dump(exclude_none=True))
        return result
    
    except Exception as e:
        logger.error(f"Error in get_outcome_distribution: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/yearly-trend", response_model=YearlyDataResponse)
async def get_yearly_trend(filters: AnalyticsFilters):
    """Get time series data"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        result = analytics_service.get_cases_by_year(filters.model_dump(exclude_none=True))
        return result
    
    except Exception as e:
        logger.error(f"Error in get_yearly_trend: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/category-statistics", response_model=CategoryStatsResponse)
async def get_category_statistics(filters: AnalyticsFilters):
    """Get statistics by category"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        result = analytics_service.get_category_statistics(filters.model_dump(exclude_none=True))
        return result
    
    except Exception as e:
        logger.error(f"Error in get_category_statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/provision-statistics")
async def get_provision_statistics(
    type: str = Query(..., description="Provision type: 'article' or 'section'"),
    value: Optional[str] = Query(None, description="Specific provision value")
):
    """Get statistics for provisions"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        if type not in ["article", "section"]:
            raise HTTPException(status_code=400, detail="Type must be 'article' or 'section'")
        
        result = analytics_service.get_provision_statistics(type, value)
        return result
    
    except Exception as e:
        logger.error(f"Error in get_provision_statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/analytics/bench-statistics", response_model=BenchStatsResponse)
async def get_bench_statistics():
    """Get bench-related statistics"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        result = analytics_service.get_bench_statistics()
        return result
    
    except Exception as e:
        logger.error(f"Error in get_bench_statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/analytics/predict-outcome", response_model=PredictionResponse)
async def predict_outcome(request: PredictionRequest):
    """Predict outcome based on case features (experimental)"""
    try:
        if not analytics_service:
            raise HTTPException(status_code=503, detail="Analytics service not initialized")
        
        result = analytics_service.predict_outcome(request.model_dump())
        return result
    
    except Exception as e:
        logger.error(f"Error in predict_outcome: {e}")
        raise HTTPException(status_code=500, detail=str(e))
