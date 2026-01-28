from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # MongoDB Configuration
    MONGODB_URI: str = os.getenv("MONGO_URL", "mongodb://localhost:27017")
    MONGODB_DATABASE: str = "supreme_court_legal_db"
    
    # Elasticsearch Configuration
    ELASTICSEARCH_URL: str = "http://localhost:9200"
    
    # Vector Database (FAISS) Configuration
    FAISS_INDEX_PATH: str = "/app/backend/faiss_index"
    
    # Google Gemini API Configuration
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Indian Kanoon API Configuration
    INDIANKANOON_API_TOKEN: str = os.getenv("INDIANKANOON_API_TOKEN", "")
    
    # Constitution PDF URL
    CONSTITUTION_PDF_URL: str = "https://cdnbbsr.s3waas.gov.in/s380537a945c7aaa788ccfcdf1b99b5d8f/uploads/2024/07/20240716890312078.pdf"
    
    # Model Configuration
    LEGAL_BERT_MODEL: str = "law-ai/InLegalBERT"  # Indian Legal BERT for better embeddings
    
    # Data Paths
    DATA_DIR: str = "/app/data"
    CASES_CSV: str = "/app/data/supreme_court_cases.csv"
    CONSTITUTION_CSV: str = "/app/data/constitution_articles.csv"
    EMBEDDINGS_CSV: str = "/app/data/case_embeddings.csv"
    
    # API Configuration
    API_PREFIX: str = "/api"
    CORS_ORIGINS: list = ["*"]
    
    class Config:
        env_file = ".env"
        case_sensitive = False
        extra = "allow"

settings = Settings()