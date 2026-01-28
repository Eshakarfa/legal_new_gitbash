import sys
sys.path.append('/app/backend')

import pandas as pd
from datetime import datetime
from tqdm import tqdm
import logging
from repositories.mongo_repository import MongoRepository
from config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_constitution():
    """Load Constitution articles from CSV to MongoDB"""
    logger.info("Starting Constitution loading process...")
    
    # Initialize repository
    mongo_repo = MongoRepository()
    
    # Connect to database
    if not mongo_repo.connect():
        logger.error("Failed to connect to MongoDB")
        return False
    
    # Create indexes
    logger.info("Creating MongoDB indexes...")
    mongo_repo.create_indexes()
    
    # Read CSV
    logger.info(f"Reading CSV from {settings.CONSTITUTION_CSV}")
    df = pd.read_csv(settings.CONSTITUTION_CSV)
    logger.info(f"Found {len(df)} Constitution entries in CSV")
    
    # Transform data
    articles = []
    for _, row in tqdm(df.iterrows(), total=len(df), desc="Processing Constitution"):
        article_doc = {
            "article_id": row["article_id"],
            "article_number": row["article_number"],
            "article_title": row["article_title"],
            "article_text": row["article_text"],
            "part_number": row["part_number"] if pd.notna(row["part_number"]) else "",
            "part_title": row["part_title"] if pd.notna(row["part_title"]) else "",
            "created_at": datetime.utcnow()
        }
        articles.append(article_doc)
    
    # Insert into MongoDB
    logger.info("Inserting Constitution entries into MongoDB...")
    try:
        count = mongo_repo.insert_articles_bulk(articles)
        logger.info(f"Successfully inserted {count} Constitution entries into MongoDB")
    except Exception as e:
        logger.error(f"Error inserting into MongoDB: {e}")
        count = 0
    
    # Close connection
    mongo_repo.disconnect()
    
    # Summary
    logger.info("\n" + "="*60)
    logger.info("CONSTITUTION LOADING SUMMARY")
    logger.info("="*60)
    logger.info(f"Total entries in CSV: {len(df)}")
    logger.info(f"Entries inserted into MongoDB: {count}")
    logger.info("="*60)
    
    return True

if __name__ == "__main__":
    load_constitution()