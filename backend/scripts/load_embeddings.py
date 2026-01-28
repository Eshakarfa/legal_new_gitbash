import sys
sys.path.append('/app/backend')

import pandas as pd
import ast
from tqdm import tqdm
import logging
from repositories.vector_repository import VectorRepository
from repositories.mongo_repository import MongoRepository
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def parse_embedding_vector(vector_str):
    """Parse embedding vector string to list of floats"""
    try:
        # Remove brackets and split by comma
        vector_str = vector_str.strip('[]')
        vector = [float(x.strip()) for x in vector_str.split(',')]
        return vector
    except Exception as e:
        logger.error(f"Error parsing vector: {e}")
        return None

def load_embeddings():
    """Load embeddings from CSV to FAISS vector database"""
    logger.info("Starting embeddings loading process...")
    
    # Initialize repositories
    vector_repo = VectorRepository()
    mongo_repo = MongoRepository()
    
    # Connect to databases
    if not vector_repo.connect():
        logger.error("Failed to initialize FAISS")
        return False
    
    if not mongo_repo.connect():
        logger.error("Failed to connect to MongoDB")
        return False
    
    # Read embeddings CSV
    logger.info(f"Reading embeddings from {settings.EMBEDDINGS_CSV}")
    df = pd.read_csv(settings.EMBEDDINGS_CSV)
    logger.info(f"Found {len(df)} embeddings in CSV")
    
    # Process embeddings
    embeddings_to_insert = []
    failed_count = 0
    
    for _, row in tqdm(df.iterrows(), total=len(df), desc="Processing embeddings"):
        case_id = row["case_id"]
        
        # Parse embedding vector
        vector = parse_embedding_vector(row["embedding_vector"])
        if vector is None:
            logger.warning(f"Skipping {case_id}: Failed to parse vector")
            failed_count += 1
            continue
        
        # Verify vector dimension
        if len(vector) != 768:
            logger.warning(f"Skipping {case_id}: Vector dimension {len(vector)} != 768")
            failed_count += 1
            continue
        
        # Fetch metadata from MongoDB
        case_metadata = mongo_repo.get_case_by_id(case_id)
        if case_metadata is None:
            logger.warning(f"Skipping {case_id}: Case not found in MongoDB")
            failed_count += 1
            continue
        
        # Prepare metadata for vector DB
        metadata = {
            "case_id": case_id,
            "case_title": case_metadata.get("case_title", ""),
            "category": case_metadata.get("category", ""),
            "decision_outcome": case_metadata.get("decision_outcome", ""),
            "year": case_metadata.get("year", 0)
        }
        
        embeddings_to_insert.append((case_id, vector, metadata))
    
    # Insert embeddings in bulk
    logger.info(f"Inserting {len(embeddings_to_insert)} embeddings into FAISS...")
    try:
        count = vector_repo.insert_embeddings_bulk(embeddings_to_insert)
        logger.info(f"Successfully inserted {count} embeddings into FAISS")
    except Exception as e:
        logger.error(f"Error inserting embeddings: {e}")
        count = 0
    
    # Save index to disk
    logger.info("Saving FAISS index to disk...")
    vector_repo.save_index()
    
    # Close connections
    vector_repo.disconnect()
    mongo_repo.disconnect()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("EMBEDDINGS LOADING SUMMARY")
    logger.info("="*60)
    logger.info(f"Total embeddings in CSV: {len(df)}")
    logger.info(f"Successfully inserted: {count}")
    logger.info(f"Failed: {failed_count}")
    logger.info(f"FAISS index saved to: {settings.FAISS_INDEX_PATH}")
    logger.info("="*60)
    
    return True

if __name__ == "__main__":
    load_embeddings()