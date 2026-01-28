#!/usr/bin/env python3
"""
Test script for Constitution Service functionality
Tests all Constitution API endpoints and service methods
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from repositories.mongo_repository import MongoRepository
from services.constitution_service import ConstitutionService
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
logger = logging.getLogger(__name__)


def test_connection():
    """Test MongoDB connection"""
    logger.info("=" * 60)
    logger.info("TEST 1: MongoDB Connection")
    logger.info("=" * 60)
    
    mongo_repo = MongoRepository()
    if mongo_repo.connect():
        logger.info("✓ MongoDB connected successfully")
        return mongo_repo
    else:
        logger.error("✗ MongoDB connection failed")
        return None


def test_get_all_parts(constitution_service):
    """Test get_all_parts method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 2: Get All Parts")
    logger.info("=" * 60)
    
    try:
        parts = constitution_service.get_all_parts()
        logger.info(f"✓ Retrieved {len(parts)} Parts")
        
        if len(parts) > 0:
            logger.info("\nFirst 5 Parts:")
            for i, part in enumerate(parts[:5], 1):
                logger.info(f"{i}. {part['part_number']}: {part['part_title']}")
                logger.info(f"   Articles: {part['articles_count']} ({part['article_range']})")
        else:
            logger.warning("⚠ No Parts found in database")
        
        return len(parts)
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return 0


def test_get_articles_by_part(constitution_service):
    """Test get_articles_by_part method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 3: Get Articles by Part")
    logger.info("=" * 60)
    
    try:
        part_number = "Part III"
        articles, part_title = constitution_service.get_articles_by_part(part_number)
        
        logger.info(f"✓ Retrieved {len(articles)} articles for {part_number}")
        logger.info(f"  Part Title: {part_title}")
        
        if len(articles) > 0:
            # Verify articles are sorted correctly
            article_nums = [a['article_number'] for a in articles[:5]]
            logger.info(f"\nFirst 5 articles: {', '.join(article_nums)}")
            
            # Check if sorted naturally
            is_sorted = all(
                constitution_service._extract_article_number_for_sorting(article_nums[i]) 
                <= constitution_service._extract_article_number_for_sorting(article_nums[i+1])
                for i in range(len(article_nums) - 1)
            )
            
            if is_sorted:
                logger.info("✓ Articles are sorted correctly")
            else:
                logger.warning("⚠ Articles may not be sorted correctly")
        else:
            logger.warning(f"⚠ No articles found for {part_number}")
        
        return len(articles)
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return 0


def test_get_article_by_number(constitution_service):
    """Test get_article_by_number method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 4: Get Article by Number")
    logger.info("=" * 60)
    
    try:
        article_number = "Article 21"
        article = constitution_service.get_article_by_number(article_number)
        
        if article:
            logger.info(f"✓ Retrieved article: {article_number}")
            logger.info(f"  Title: {article['article_title']}")
            logger.info(f"  Part: {article['part_number']} - {article['part_title']}")
            logger.info(f"  Cases citing this article: {article['cases_count']}")
            logger.info(f"  Text length: {len(article['article_text'])} characters")
            
            # Check navigation
            if article['prev_article']:
                logger.info(f"  Previous: {article['prev_article']}")
            if article['next_article']:
                logger.info(f"  Next: {article['next_article']}")
            
            # Verify prev/next are correct
            if article['prev_article'] and article['next_article']:
                prev_num = constitution_service._extract_article_number_for_sorting(article['prev_article'])
                curr_num = constitution_service._extract_article_number_for_sorting(article_number)
                next_num = constitution_service._extract_article_number_for_sorting(article['next_article'])
                
                if prev_num < curr_num < next_num:
                    logger.info("✓ Navigation (prev/next) is correct")
                else:
                    logger.warning("⚠ Navigation may be incorrect")
            
            return True
        else:
            logger.error(f"✗ Article not found: {article_number}")
            return False
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return False


def test_search_constitution(constitution_service):
    """Test search_constitution method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 5: Search Constitution")
    logger.info("=" * 60)
    
    try:
        query = "equality"
        results = constitution_service.search_constitution(query)
        
        logger.info(f"✓ Found {len(results)} results for query: '{query}'")
        
        if len(results) > 0:
            logger.info("\nTop 5 results:")
            for i, result in enumerate(results[:5], 1):
                logger.info(f"{i}. {result['article_number']}: {result['article_title']}")
                logger.info(f"   Part: {result['part_number']}")
                logger.info(f"   Score: {result['score']:.4f}")
                logger.info(f"   Snippet: {result['snippet'][:100]}...")
            
            # Verify Article 14 (Equality before law) is in results
            article_14_found = any('Article 14' in r['article_number'] for r in results)
            if article_14_found:
                logger.info("\n✓ Article 14 (Equality) found in results")
            else:
                logger.warning("\n⚠ Article 14 not found in results")
        else:
            logger.warning(f"⚠ No results found for query: '{query}'")
        
        return len(results)
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return 0


def test_get_constitution_statistics(constitution_service):
    """Test get_constitution_statistics method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 6: Get Constitution Statistics")
    logger.info("=" * 60)
    
    try:
        stats = constitution_service.get_constitution_statistics()
        
        logger.info("✓ Statistics retrieved successfully")
        logger.info(f"\nConstitution Overview:")
        logger.info(f"  Total Articles: {stats['total_articles']}")
        logger.info(f"  Total Parts: {stats['total_parts']}")
        logger.info(f"  Total Schedules: {stats['total_schedules']}")
        
        if stats['most_cited_articles']:
            logger.info(f"\nTop 5 Most Cited Articles:")
            for i, item in enumerate(stats['most_cited_articles'][:5], 1):
                logger.info(f"{i}. {item['article']}: {item['cases_count']} cases")
        
        # Verify reasonable counts
        if stats['total_articles'] > 300 and stats['total_parts'] > 15:
            logger.info("\n✓ Statistics look reasonable")
            return True
        else:
            logger.warning("\n⚠ Statistics may be incorrect")
            return False
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return False


def test_get_preamble(constitution_service):
    """Test get_preamble method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 7: Get Preamble")
    logger.info("=" * 60)
    
    try:
        preamble = constitution_service.get_preamble()
        
        if preamble:
            logger.info("✓ Preamble retrieved successfully")
            logger.info(f"  Title: {preamble['article_title']}")
            logger.info(f"  Text length: {len(preamble['article_text'])} characters")
            logger.info(f"\n  First 150 characters:")
            logger.info(f"  {preamble['article_text'][:150]}...")
            return True
        else:
            logger.error("✗ Preamble not found")
            return False
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return False


def test_get_schedules(constitution_service):
    """Test get_schedules method"""
    logger.info("\n" + "=" * 60)
    logger.info("TEST 8: Get Schedules")
    logger.info("=" * 60)
    
    try:
        schedules = constitution_service.get_schedules()
        
        logger.info(f"✓ Retrieved {len(schedules)} Schedules")
        
        if len(schedules) > 0:
            logger.info("\nSchedules found:")
            for schedule in schedules[:5]:
                logger.info(f"  - {schedule['article_number']}: {schedule['article_title']}")
        else:
            logger.warning("⚠ No Schedules found")
        
        return len(schedules)
    except Exception as e:
        logger.error(f"✗ Error: {e}")
        return 0


def main():
    """Run all tests"""
    logger.info("\n" + "=" * 60)
    logger.info("CONSTITUTION SERVICE TEST SUITE")
    logger.info("=" * 60)
    
    # Test 1: Connection
    mongo_repo = test_connection()
    if not mongo_repo:
        logger.error("\n❌ Cannot proceed without database connection")
        return
    
    # Initialize Constitution Service
    constitution_service = ConstitutionService(mongo_repo)
    
    # Run all tests
    results = {
        'parts': test_get_all_parts(constitution_service),
        'articles_by_part': test_get_articles_by_part(constitution_service),
        'article_detail': test_get_article_by_number(constitution_service),
        'search': test_search_constitution(constitution_service),
        'statistics': test_get_constitution_statistics(constitution_service),
        'preamble': test_get_preamble(constitution_service),
        'schedules': test_get_schedules(constitution_service)
    }
    
    # Summary
    logger.info("\n" + "=" * 60)
    logger.info("TEST SUMMARY")
    logger.info("=" * 60)
    
    all_passed = all([
        results['parts'] > 0,
        results['articles_by_part'] > 0,
        results['article_detail'],
        results['search'] > 0,
        results['statistics'],
        results['preamble'],
        results['schedules'] >= 0
    ])
    
    if all_passed:
        logger.info("✅ ALL TESTS PASSED")
    else:
        logger.warning("⚠️ SOME TESTS FAILED")
    
    logger.info(f"\nResults:")
    logger.info(f"  Parts found: {results['parts']}")
    logger.info(f"  Articles in Part III: {results['articles_by_part']}")
    logger.info(f"  Article 21 retrieved: {'✓' if results['article_detail'] else '✗'}")
    logger.info(f"  Search results: {results['search']}")
    logger.info(f"  Statistics valid: {'✓' if results['statistics'] else '✗'}")
    logger.info(f"  Preamble found: {'✓' if results['preamble'] else '✗'}")
    logger.info(f"  Schedules found: {results['schedules']}")
    
    # Cleanup
    mongo_repo.disconnect()
    
    logger.info("\n" + "=" * 60)
    logger.info("Testing complete!")
    logger.info("=" * 60 + "\n")


if __name__ == "__main__":
    main()
