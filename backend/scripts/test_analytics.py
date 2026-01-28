#!/usr/bin/env python3
"""
Script to test analytics functionality
"""
import sys
sys.path.append('/app/backend')

import logging
from pymongo import MongoClient
from config import settings
from services.analytics_service import AnalyticsService
from repositories.mongo_repository import MongoRepository

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_outcome_distribution(service):
    """Test outcome distribution query"""
    logger.info("\n" + "="*50)
    logger.info("TEST 1: Outcome Distribution (No Filters)")
    logger.info("="*50)
    
    result = service.get_outcome_distribution()
    logger.info(f"Total cases: {result['total_cases']}")
    logger.info(f"Distribution:")
    for outcome, data in result['distribution'].items():
        logger.info(f"  {outcome}: {data['count']} cases ({data['percentage']}%)")
    
    # Verify totals
    total = sum(d['count'] for d in result['distribution'].values())
    assert total == result['total_cases'], "Total mismatch!"
    logger.info("✓ Test passed")

def test_outcome_distribution_filtered(service):
    """Test outcome distribution with filters"""
    logger.info("\n" + "="*50)
    logger.info("TEST 2: Outcome Distribution (With Filters)")
    logger.info("="*50)
    
    filters = {
        "category": "Criminal",
        "year_from": 2015,
        "year_to": 2020
    }
    
    result = service.get_outcome_distribution(filters)
    logger.info(f"Filters: {filters}")
    logger.info(f"Total cases: {result['total_cases']}")
    logger.info(f"Distribution:")
    for outcome, data in result['distribution'].items():
        logger.info(f"  {outcome}: {data['count']} cases ({data['percentage']}%)")
    
    logger.info("✓ Test passed")

def test_yearly_trend(service):
    """Test yearly trend data"""
    logger.info("\n" + "="*50)
    logger.info("TEST 3: Yearly Trend")
    logger.info("="*50)
    
    result = service.get_cases_by_year()
    logger.info(f"Years covered: {len(result['yearly_data'])}")
    
    total = sum(y['total_cases'] for y in result['yearly_data'])
    logger.info(f"Total cases across all years: {total}")
    
    # Show first 5 years
    logger.info("First 5 years:")
    for year_data in result['yearly_data'][:5]:
        logger.info(f"  {year_data['year']}: {year_data['total_cases']} cases")
        logger.info(f"    Breakdown: {year_data['outcome_breakdown']}")
    
    logger.info("✓ Test passed")

def test_category_statistics(service):
    """Test category statistics"""
    logger.info("\n" + "="*50)
    logger.info("TEST 4: Category Statistics")
    logger.info("="*50)
    
    result = service.get_category_statistics()
    logger.info(f"Categories found: {len(result['category_stats'])}")
    
    total = sum(c['total_cases'] for c in result['category_stats'])
    logger.info(f"Total cases: {total}")
    
    logger.info("\nTop 3 categories:")
    for cat in result['category_stats'][:3]:
        logger.info(f"  {cat['category']}: {cat['total_cases']} cases")
        logger.info(f"    Success rate: {cat['success_rate']}%")
        logger.info(f"    Avg bench size: {cat['avg_bench_size']}")
        logger.info(f"    Outcome distribution: {cat['outcome_distribution']}")
    
    logger.info("✓ Test passed")

def test_provision_statistics(service):
    """Test provision statistics"""
    logger.info("\n" + "="*50)
    logger.info("TEST 5: Provision Statistics (Articles)")
    logger.info("="*50)
    
    result = service.get_provision_statistics("article")
    logger.info(f"Top provisions found: {len(result['top_provisions'])}")
    
    logger.info("\nTop 10 most cited articles:")
    for i, prov in enumerate(result['top_provisions'], 1):
        logger.info(f"  {i}. {prov['provision']}: {prov['cases_count']} cases (Success rate: {prov['success_rate']}%)")
    
    # Check if Article 21 is in top 10
    article_21_found = any(p['provision'] == 'Article 21' for p in result['top_provisions'])
    logger.info(f"\nArticle 21 in top 10: {article_21_found}")
    
    logger.info("✓ Test passed")

def test_prediction(service):
    """Test outcome prediction"""
    logger.info("\n" + "="*50)
    logger.info("TEST 6: Outcome Prediction")
    logger.info("="*50)
    
    test_features = {
        "category": "Criminal",
        "case_type": "Criminal Appeal",
        "bench_size": 2,
        "articles_mentioned": ["Article 21"],
        "sections_mentioned": ["Section 302 IPC"],
        "year": 2024
    }
    
    logger.info(f"Test case features: {test_features}")
    
    result = service.predict_outcome(test_features)
    logger.info(f"\nPrediction:")
    for outcome, prob in result['prediction'].items():
        logger.info(f"  {outcome}: {prob*100:.1f}%")
    
    logger.info(f"\nConfidence: {result['confidence']}")
    logger.info(f"Similar cases: {result['similar_cases_count']}")
    logger.info(f"Model accuracy: {result['model_accuracy']}")
    
    # Verify probabilities sum to ~1.0
    if result['prediction']:
        total_prob = sum(result['prediction'].values())
        assert abs(total_prob - 1.0) < 0.01, f"Probabilities don't sum to 1.0: {total_prob}"
        logger.info(f"✓ Probabilities sum to {total_prob:.2f}")
    
    logger.info("✓ Test passed")

def main():
    """Run all tests"""
    try:
        # Initialize repository and service
        logger.info("Initializing MongoDB repository...")
        mongo_repo = MongoRepository()
        mongo_repo.connect()
        
        logger.info("Initializing Analytics Service...")
        analytics_service = AnalyticsService(mongo_repo)
        
        # Run tests
        test_outcome_distribution(analytics_service)
        test_outcome_distribution_filtered(analytics_service)
        test_yearly_trend(analytics_service)
        test_category_statistics(analytics_service)
        test_provision_statistics(analytics_service)
        test_prediction(analytics_service)
        
        logger.info("\n" + "="*50)
        logger.info("ALL TESTS PASSED!")
        logger.info("="*50)
        
        mongo_repo.disconnect()
        
    except Exception as e:
        logger.error(f"Error in testing: {e}", exc_info=True)
        raise

if __name__ == "__main__":
    main()
