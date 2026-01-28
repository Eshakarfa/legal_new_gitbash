import sys
sys.path.append('/app/backend')

import pandas as pd
from datetime import datetime
from tqdm import tqdm
import logging
from repositories.mongo_repository import MongoRepository
from repositories.elasticsearch_repository import ElasticsearchRepository
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def parse_pipe_separated(value):
    """Convert pipe-separated string to list"""
    if pd.isna(value) or value == "":
        return []
    return [item.strip() for item in str(value).split('|') if item.strip()]

def parse_date(date_str):
    """Parse date string to datetime object"""
    if pd.isna(date_str) or date_str == "":
        return None
    try:
        # Try DD-MM-YYYY format first (as in the CSV)
        return datetime.strptime(str(date_str), "%d-%m-%Y")
    except:
        try:
            # Fallback to YYYY-MM-DD format
            return datetime.strptime(str(date_str), "%Y-%m-%d")
        except:
            logger.warning(f"Could not parse date: {date_str}")
            return None

def load_cases():
    """Load cases from CSV to MongoDB and Elasticsearch"""
    logger.info("Starting case loading process...")
    
    # Initialize repositories
    mongo_repo = MongoRepository()
    es_repo = ElasticsearchRepository()
    
    # Connect to databases
    if not mongo_repo.connect():
        logger.error("Failed to connect to MongoDB")
        return False
    
    if not es_repo.connect():
        logger.error("Failed to connect to Elasticsearch")
        return False
    
    # Create indexes
    logger.info("Creating MongoDB indexes...")
    mongo_repo.create_indexes()
    
    logger.info("Creating Elasticsearch index...")
    es_repo.create_index()
    
    # Read CSV
    logger.info(f"Reading CSV from {settings.CASES_CSV}")
    df = pd.read_csv(settings.CASES_CSV)
    logger.info(f"Found {len(df)} cases in CSV")
    
    # Transform data
    cases = []
    for _, row in tqdm(df.iterrows(), total=len(df), desc="Processing cases"):
        case_doc = {
            "case_id": row["case_id"],
            "case_title": row["case_title"],
            "case_number": row["case_number"],
            "date_of_judgment": parse_date(row["date_of_judgment"]),
            "bench_judges": parse_pipe_separated(row["bench_judges"]),
            "bench_size": int(row["bench_size"]) if pd.notna(row["bench_size"]) else 0,
            "case_type": row["case_type"],
            "category": row["category"],
            "indian_kanoon_url": row["indian_kanoon_url"],
            "citations": parse_pipe_separated(row["citations"]),
            "case_summary": row["case_summary"],
            "judgment_summary": row["judgment_summary"],
            "articles_mentioned": parse_pipe_separated(row["articles_mentioned"]),
            "sections_mentioned": parse_pipe_separated(row["sections_mentioned"]),
            "acts_mentioned": parse_pipe_separated(row["acts_mentioned"]),
            "decision_outcome": row["decision_outcome"],
            "year": int(row["year"]) if pd.notna(row["year"]) else 0,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        cases.append(case_doc)
    
    # Insert into MongoDB
    logger.info("Inserting cases into MongoDB...")
    try:
        mongo_count = mongo_repo.insert_cases_bulk(cases)
        logger.info(f"Successfully inserted {mongo_count} cases into MongoDB")
    except Exception as e:
        logger.error(f"Error inserting into MongoDB: {e}")
        mongo_count = 0
    
    # Prepare for Elasticsearch (convert datetime to string and remove _id)
    es_cases = []
    for case in cases:
        es_case = case.copy()
        if es_case.get("date_of_judgment"):
            es_case["date_of_judgment"] = es_case["date_of_judgment"].isoformat()
        es_case.pop("created_at", None)
        es_case.pop("updated_at", None)
        es_case.pop("_id", None)  # Remove MongoDB _id if present
        es_cases.append(es_case)
    
    # Insert into Elasticsearch
    logger.info("Indexing cases into Elasticsearch...")
    try:
        es_count = es_repo.index_cases_bulk(es_cases)
        logger.info(f"Successfully indexed {es_count} cases into Elasticsearch")
    except Exception as e:
        logger.error(f"Error indexing into Elasticsearch: {e}")
        es_count = 0
    
    # Close connections
    mongo_repo.disconnect()
    es_repo.disconnect()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("CASE LOADING SUMMARY")
    logger.info("="*60)
    logger.info(f"Total cases in CSV: {len(df)}")
    logger.info(f"Cases inserted into MongoDB: {mongo_count}")
    logger.info(f"Cases indexed into Elasticsearch: {es_count}")
    logger.info("="*60)
    
    return True

if __name__ == "__main__":
    load_cases()