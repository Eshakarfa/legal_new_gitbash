from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import logging
from typing import Optional

from config import settings
from repositories.mongo_repository import MongoRepository
from repositories.elasticsearch_repository import ElasticsearchRepository
from repositories.vector_repository import VectorRepository
from services.search_service import SearchService
from services.case_service import CaseService
from services.rag_service import RAGService
from services.constitution_service import ConstitutionService
from services.analytics_service import AnalyticsService
from api import search as search_api
from api import cases as cases_api
from api import chat as chat_api
from api import constitution as constitution_api
from api import analytics as analytics_api
from api import legal_research as legal_research_api

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Global repository instances
mongo_repo = None
es_repo = None
vector_repo = None
search_service = None
case_service = None
rag_service = None
constitution_service = None
analytics_service = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifespan (startup and shutdown)"""
    global mongo_repo, es_repo, vector_repo, search_service, case_service, rag_service, constitution_service, analytics_service
    
    # Startup
    logger.info("Starting Legal Research Assistant API...")
    
    # Initialize MongoDB
    mongo_repo = MongoRepository()
    if mongo_repo.connect():
        logger.info("✓ MongoDB connected")
    else:
        logger.error("✗ MongoDB connection failed")
    
    # Initialize Elasticsearch
    es_repo = ElasticsearchRepository()
    if es_repo.connect():
        logger.info("✓ Elasticsearch connected")
    else:
        logger.error("✗ Elasticsearch connection failed")
    
    # Initialize Vector DB (FAISS)
    vector_repo = VectorRepository()
    if vector_repo.connect():
        logger.info("✓ Vector DB (FAISS) connected")
    else:
        logger.error("✗ Vector DB connection failed")
    
    # Initialize Search Service
    if mongo_repo and es_repo and vector_repo:
        search_service = SearchService(mongo_repo, es_repo, vector_repo)
        search_api.search_service = search_service
        logger.info("✓ Search Service initialized")
    else:
        logger.error("✗ Search Service initialization failed")
    
    # Initialize Case Service
    if mongo_repo and vector_repo:
        case_service = CaseService(mongo_repo, vector_repo)
        cases_api.case_service = case_service
        logger.info("✓ Case Service initialized")
    else:
        logger.error("✗ Case Service initialization failed")
    
    # Initialize RAG Service
    if mongo_repo and vector_repo:
        rag_service = RAGService(mongo_repo, vector_repo)
        chat_api.rag_service = rag_service
        logger.info("✓ RAG Service initialized")
    else:
        logger.error("✗ RAG Service initialization failed")
    
    # Initialize Constitution Service
    if mongo_repo:
        constitution_service = ConstitutionService(mongo_repo)
        constitution_api.constitution_service = constitution_service
        logger.info("✓ Constitution Service initialized")
    else:
        logger.error("✗ Constitution Service initialization failed")
    
    # Initialize Analytics Service
    if mongo_repo:
        analytics_service = AnalyticsService(mongo_repo)
        analytics_api.analytics_service = analytics_service
        logger.info("✓ Analytics Service initialized")
    else:
        logger.error("✗ Analytics Service initialization failed")
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down application...")
    if mongo_repo:
        mongo_repo.disconnect()
    if es_repo:
        es_repo.disconnect()
    if vector_repo:
        vector_repo.disconnect()
    logger.info("Application shutdown complete")

# Create FastAPI app
app = FastAPI(
    title="Legal Research Assistant API",
    description="API for Supreme Court of India case research with AI-powered search",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(search_api.router, prefix="/api", tags=["Search"])
app.include_router(cases_api.router, prefix="/api", tags=["Cases"])
app.include_router(chat_api.router, prefix="/api", tags=["Chat"])
app.include_router(constitution_api.router, prefix="/api", tags=["Constitution"])
app.include_router(analytics_api.router, prefix="/api", tags=["Analytics"])
app.include_router(legal_research_api.router, prefix="/api", tags=["Legal Research"])

# ========== HEALTH CHECK ENDPOINTS ==========

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "message": "Legal Research Assistant API is running",
        "version": "1.0.0"
    }

@app.get("/api/test")
async def test_endpoint():
    """Test endpoint"""
    return {"message": "API is working"}

# ========== DATABASE STATUS ENDPOINTS ==========

@app.get("/api/mongodb/cases/count")
async def get_cases_count():
    """Get total count of cases in MongoDB"""
    try:
        if not mongo_repo:
            raise HTTPException(status_code=503, detail="MongoDB not connected")
        
        count = mongo_repo.count_cases()
        return {
            "database": "MongoDB",
            "collection": "cases",
            "count": count
        }
    except Exception as e:
        logger.error(f"Error getting cases count: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/constitution/count")
async def get_constitution_count():
    """Get total count of Constitution entries in MongoDB"""
    try:
        if not mongo_repo:
            raise HTTPException(status_code=503, detail="MongoDB not connected")
        
        count = mongo_repo.count_constitution_entries()
        return {
            "database": "MongoDB",
            "collection": "constitution",
            "count": count
        }
    except Exception as e:
        logger.error(f"Error getting constitution count: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/embeddings/count")
async def get_embeddings_count():
    """Get total count of embeddings in Vector DB"""
    try:
        if not vector_repo:
            raise HTTPException(status_code=503, detail="Vector DB not connected")
        
        count = vector_repo.count_embeddings()
        return {
            "database": "Vector DB (FAISS)",
            "count": count
        }
    except Exception as e:
        logger.error(f"Error getting embeddings count: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/elasticsearch/count")
async def get_elasticsearch_count():
    """Get total count of documents in Elasticsearch"""
    try:
        if not es_repo:
            raise HTTPException(status_code=503, detail="Elasticsearch not connected")
        
        count = es_repo.count_documents()
        return {
            "database": "Elasticsearch",
            "index": "cases_index",
            "count": count
        }
    except Exception as e:
        logger.error(f"Error getting Elasticsearch count: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# ========== TEST SEARCH ENDPOINTS ==========

@app.get("/api/test-search")
async def test_search(query: str = Query(..., description="Search query")):
    """Test Elasticsearch search functionality"""
    try:
        if not es_repo:
            raise HTTPException(status_code=503, detail="Elasticsearch not connected")
        
        results = es_repo.keyword_search(query, page_size=5)
        return {
            "query": query,
            "total_results": len(results),
            "results": results
        }
    except Exception as e:
        logger.error(f"Error in test search: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Note: Case endpoints are now handled by cases_api router
# @app.get("/api/cases/{case_id}") - moved to api/cases.py

@app.get("/api/status")
async def get_status():
    """Get overall system status"""
    try:
        mongo_connected = mongo_repo is not None
        es_connected = es_repo is not None
        vector_connected = vector_repo is not None
        
        mongo_count = mongo_repo.count_cases() if mongo_connected else 0
        es_count = es_repo.count_documents() if es_connected else 0
        vector_count = vector_repo.count_embeddings() if vector_connected else 0
        constitution_count = mongo_repo.count_constitution_entries() if mongo_connected else 0
        
        return {
            "status": "operational",
            "databases": {
                "mongodb": {
                    "connected": mongo_connected,
                    "cases_count": mongo_count,
                    "constitution_count": constitution_count
                },
                "elasticsearch": {
                    "connected": es_connected,
                    "documents_count": es_count
                },
                "vector_db": {
                    "connected": vector_connected,
                    "embeddings_count": vector_count
                }
            }
        }
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        return {
            "status": "error",
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)