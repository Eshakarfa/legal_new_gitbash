import sys
sys.path.append('/app/backend')

import logging
from repositories.mongo_repository import MongoRepository
from repositories.elasticsearch_repository import ElasticsearchRepository
from repositories.vector_repository import VectorRepository
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def verify_setup():
    """Verify all databases are properly set up and populated"""
    logger.info("\n" + "="*70)
    logger.info("LEGAL RESEARCH ASSISTANT - SETUP VERIFICATION")
    logger.info("="*70 + "\n")
    
    all_checks_passed = True
    
    # ========== MONGODB VERIFICATION ==========
    logger.info("1. MongoDB Verification")
    logger.info("-" * 70)
    
    mongo_repo = MongoRepository()
    if not mongo_repo.connect():
        logger.error("  ✗ Failed to connect to MongoDB")
        all_checks_passed = False
    else:
        logger.info("  ✓ MongoDB connection successful")
        
        # Check cases collection
        cases_count = mongo_repo.count_cases()
        logger.info(f"  ✓ Cases collection: {cases_count} documents")
        if cases_count != 149:
            logger.warning(f"    ⚠ Expected 149 cases, found {cases_count}")
        
        # Check constitution collection
        constitution_count = mongo_repo.count_constitution_entries()
        logger.info(f"  ✓ Constitution collection: {constitution_count} documents")
        if constitution_count < 400:
            logger.warning(f"    ⚠ Expected 400+ entries, found {constitution_count}")
        
        # Test a sample query
        sample_case = mongo_repo.get_case_by_id("SC_2017_4161")
        if sample_case:
            logger.info(f"  ✓ Sample case retrieval successful: {sample_case['case_title'][:50]}...")
        else:
            logger.error("  ✗ Failed to retrieve sample case")
            all_checks_passed = False
        
        mongo_repo.disconnect()
    
    logger.info("")
    
    # ========== ELASTICSEARCH VERIFICATION ==========
    logger.info("2. Elasticsearch Verification")
    logger.info("-" * 70)
    
    es_repo = ElasticsearchRepository()
    if not es_repo.connect():
        logger.error("  ✗ Failed to connect to Elasticsearch")
        all_checks_passed = False
    else:
        logger.info("  ✓ Elasticsearch connection successful")
        
        # Check index exists
        try:
            es_count = es_repo.count_documents()
            logger.info(f"  ✓ Cases index: {es_count} documents")
            if es_count != 149:
                logger.warning(f"    ⚠ Expected 149 documents, found {es_count}")
        except Exception as e:
            logger.error(f"  ✗ Failed to count documents: {e}")
            all_checks_passed = False
        
        # Test search
        try:
            results = es_repo.keyword_search("Article 21", page_size=3)
            if results:
                logger.info(f"  ✓ Test search successful: Found {len(results)} results for 'Article 21'")
            else:
                logger.warning("  ⚠ Test search returned no results")
        except Exception as e:
            logger.error(f"  ✗ Test search failed: {e}")
            all_checks_passed = False
        
        es_repo.disconnect()
    
    logger.info("")
    
    # ========== VECTOR DB VERIFICATION ==========
    logger.info("3. Vector DB (FAISS) Verification")
    logger.info("-" * 70)
    
    vector_repo = VectorRepository()
    if not vector_repo.connect():
        logger.error("  ✗ Failed to initialize FAISS")
        all_checks_passed = False
    else:
        logger.info("  ✓ FAISS initialization successful")
        
        # Check embeddings count
        embeddings_count = vector_repo.count_embeddings()
        logger.info(f"  ✓ Embeddings stored: {embeddings_count}")
        if embeddings_count != 149:
            logger.warning(f"    ⚠ Expected 149 embeddings, found {embeddings_count}")
        
        # Test similarity search
        if embeddings_count > 0:
            # Get a sample embedding from metadata
            sample_meta = vector_repo.metadata[0] if vector_repo.metadata else None
            if sample_meta:
                logger.info(f"  ✓ Sample embedding metadata: {sample_meta['case_id']}")
            else:
                logger.warning("  ⚠ No metadata found")
        
        vector_repo.disconnect()
    
    logger.info("")
    
    # ========== FINAL SUMMARY ==========
    logger.info("="*70)
    if all_checks_passed:
        logger.info("✓ ALL VERIFICATION CHECKS PASSED")
        logger.info("")
        logger.info("System is ready for use!")
        logger.info("")
        logger.info("Next Steps:")
        logger.info("  1. Start the FastAPI backend: uvicorn main:app --reload --host 0.0.0.0 --port 8001")
        logger.info("  2. Start the frontend: cd /app/frontend && yarn dev")
        logger.info("  3. Access the API at: http://localhost:8001/api/health")
    else:
        logger.error("✗ SOME VERIFICATION CHECKS FAILED")
        logger.error("Please review the errors above and fix them before proceeding.")
    logger.info("="*70 + "\n")

if __name__ == "__main__":
    verify_setup()
