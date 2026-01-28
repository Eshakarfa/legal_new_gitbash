from pymongo import MongoClient, ASCENDING, DESCENDING, TEXT
from typing import List, Dict, Optional, Any
from datetime import datetime, timedelta
from config import settings
import logging

logger = logging.getLogger(__name__)

class MongoRepository:
    def __init__(self):
        self.client = None
        self.db = None
        
    def connect(self):
        """Establish MongoDB connection"""
        try:
            self.client = MongoClient(settings.MONGODB_URI)
            self.db = self.client[settings.MONGODB_DATABASE]
            logger.info(f"Connected to MongoDB: {settings.MONGODB_DATABASE}")
            return True
        except Exception as e:
            logger.error(f"MongoDB connection error: {e}")
            return False
    
    def disconnect(self):
        """Close MongoDB connection"""
        if self.client:
            self.client.close()
            logger.info("MongoDB connection closed")
    
    def create_indexes(self):
        """Create all necessary indexes for collections"""
        try:
            # Cases collection indexes
            cases = self.db.cases
            cases.create_index([("case_id", ASCENDING)], unique=True)
            cases.create_index([("date_of_judgment", DESCENDING)])
            cases.create_index([("category", ASCENDING)])
            cases.create_index([("decision_outcome", ASCENDING)])
            cases.create_index([("year", DESCENDING)])
            cases.create_index([("articles_mentioned", ASCENDING)])
            cases.create_index([("sections_mentioned", ASCENDING)])
            cases.create_index([
                ("case_title", TEXT),
                ("case_summary", TEXT),
                ("judgment_summary", TEXT)
            ])
            
            # Constitution collection indexes
            constitution = self.db.constitution
            constitution.create_index([("article_id", ASCENDING)], unique=True)
            constitution.create_index([("article_number", ASCENDING)])
            constitution.create_index([("part_number", ASCENDING)])
            constitution.create_index([("article_text", TEXT)])
            
            # Cached judgments collection with TTL index
            cached_judgments = self.db.cached_judgments
            cached_judgments.create_index([("case_id", ASCENDING)], unique=True)
            cached_judgments.create_index([("expires_at", ASCENDING)], expireAfterSeconds=0)
            
            logger.info("MongoDB indexes created successfully")
            return True
        except Exception as e:
            logger.error(f"Error creating indexes: {e}")
            return False
    
    # ========== CASE OPERATIONS ==========
    
    def insert_case(self, case_doc: Dict) -> bool:
        """Insert a single case document"""
        try:
            self.db.cases.insert_one(case_doc)
            return True
        except Exception as e:
            logger.error(f"Error inserting case {case_doc.get('case_id')}: {e}")
            return False
    
    def insert_cases_bulk(self, cases: List[Dict]) -> int:
        """Insert multiple cases in bulk"""
        try:
            result = self.db.cases.insert_many(cases, ordered=False)
            return len(result.inserted_ids)
        except Exception as e:
            logger.error(f"Error in bulk insert: {e}")
            return 0
    
    def get_case_by_id(self, case_id: str) -> Optional[Dict]:
        """Fetch a single case by case_id"""
        try:
            case = self.db.cases.find_one({"case_id": case_id}, {"_id": 0})
            return case
        except Exception as e:
            logger.error(f"Error fetching case {case_id}: {e}")
            return None
    
    def get_cases_by_filter(self, filters: Dict = {}, page: int = 1, page_size: int = 10) -> List[Dict]:
        """Get cases with filters and pagination"""
        try:
            skip = (page - 1) * page_size
            cases = list(self.db.cases.find(filters, {"_id": 0})
                        .skip(skip)
                        .limit(page_size)
                        .sort("date_of_judgment", DESCENDING))
            return cases
        except Exception as e:
            logger.error(f"Error fetching cases: {e}")
            return []
    
    def get_cases_by_provision(self, provision: str) -> List[Dict]:
        """Find cases mentioning specific Article or Section"""
        try:
            cases = list(self.db.cases.find({
                "$or": [
                    {"articles_mentioned": provision},
                    {"sections_mentioned": provision}
                ]
            }, {"_id": 0}))
            return cases
        except Exception as e:
            logger.error(f"Error fetching cases by provision: {e}")
            return []
    
    def count_cases(self, filters: Dict = {}) -> int:
        """Count cases matching filters"""
        try:
            return self.db.cases.count_documents(filters)
        except Exception as e:
            logger.error(f"Error counting cases: {e}")
            return 0
    
    def text_search_cases(self, query: str, filters: Dict = {}, page: int = 1, page_size: int = 20) -> tuple[List[Dict], int]:
        """
        Full-text search using MongoDB text index
        Returns (results, total_count)
        """
        try:
            # Build text search query
            search_query = {
                "$text": {"$search": query}
            }
            
            # Merge with filters
            if filters:
                search_query.update(filters)
            
            # Count total
            total = self.db.cases.count_documents(search_query)
            
            # Execute search with pagination
            skip = (page - 1) * page_size
            cases = list(self.db.cases.find(
                search_query,
                {"_id": 0, "score": {"$meta": "textScore"}}
            ).sort([("score", {"$meta": "textScore"})])
              .skip(skip)
              .limit(page_size))
            
            return cases, total
        except Exception as e:
            logger.error(f"Error in text search: {e}")
            return [], 0

    
    # ========== CONSTITUTION OPERATIONS ==========
    
    def insert_article(self, article_doc: Dict) -> bool:
        """Insert a single Constitution article"""
        try:
            self.db.constitution.insert_one(article_doc)
            return True
        except Exception as e:
            logger.error(f"Error inserting article: {e}")
            return False
    
    def insert_articles_bulk(self, articles: List[Dict]) -> int:
        """Insert multiple articles in bulk"""
        try:
            result = self.db.constitution.insert_many(articles, ordered=False)
            return len(result.inserted_ids)
        except Exception as e:
            logger.error(f"Error in bulk article insert: {e}")
            return 0
    
    def get_article(self, article_number: str) -> Optional[Dict]:
        """Fetch Constitution article by article number"""
        try:
            article = self.db.constitution.find_one(
                {"article_number": article_number},
                {"_id": 0}
            )
            return article
        except Exception as e:
            logger.error(f"Error fetching article: {e}")
            return None
    
    def search_constitution(self, query: str) -> List[Dict]:
        """Text search in Constitution"""
        try:
            articles = list(self.db.constitution.find(
                {"$text": {"$search": query}},
                {"_id": 0, "score": {"$meta": "textScore"}}
            ).sort([("score", {"$meta": "textScore"})]).limit(10))
            return articles
        except Exception as e:
            logger.error(f"Error searching constitution: {e}")
            return []
    
    def count_constitution_entries(self) -> int:
        """Count total Constitution entries"""
        try:
            return self.db.constitution.count_documents({})
        except Exception as e:
            logger.error(f"Error counting constitution entries: {e}")
            return 0
    
    # ========== CACHED JUDGMENT OPERATIONS ==========
    
    def cache_judgment(self, case_id: str, full_text: str, chunks: List[Dict]) -> bool:
        """Cache full judgment with 24-hour expiry"""
        try:
            doc = {
                "case_id": case_id,
                "full_judgment_text": full_text,
                "chunks": chunks,
                "fetched_at": datetime.utcnow(),
                "expires_at": datetime.utcnow() + timedelta(hours=24)
            }
            self.db.cached_judgments.replace_one(
                {"case_id": case_id},
                doc,
                upsert=True
            )
            return True
        except Exception as e:
            logger.error(f"Error caching judgment: {e}")
            return False
    
    def get_cached_judgment(self, case_id: str) -> Optional[Dict]:
        """Retrieve cached judgment if available"""
        try:
            cached = self.db.cached_judgments.find_one(
                {"case_id": case_id},
                {"_id": 0}
            )
            return cached
        except Exception as e:
            logger.error(f"Error fetching cached judgment: {e}")
            return None
    
    # ========== PROVISION AGGREGATION OPERATIONS ==========
    
    def get_unique_articles_with_counts(self) -> List[Dict]:
        """Get all unique articles with case counts"""
        try:
            pipeline = [
                {"$unwind": "$articles_mentioned"},
                {"$group": {
                    "_id": "$articles_mentioned",
                    "case_count": {"$sum": 1}
                }},
                {"$sort": {"case_count": -1}},
                {"$project": {
                    "_id": 0,
                    "article": "$_id",
                    "case_count": 1
                }}
            ]
            articles = list(self.db.cases.aggregate(pipeline))
            return articles
        except Exception as e:
            logger.error(f"Error getting unique articles: {e}")
            return []
    
    def get_unique_sections_with_counts(self) -> List[Dict]:
        """Get all unique sections with case counts"""
        try:
            pipeline = [
                {"$unwind": "$sections_mentioned"},
                {"$group": {
                    "_id": "$sections_mentioned",
                    "case_count": {"$sum": 1}
                }},
                {"$sort": {"case_count": -1}},
                {"$project": {
                    "_id": 0,
                    "section": "$_id",
                    "case_count": 1
                }}
            ]
            sections = list(self.db.cases.aggregate(pipeline))
            return sections
        except Exception as e:
            logger.error(f"Error getting unique sections: {e}")
            return []
    
    def get_cases_by_articles(self, article: str, page: int = 1, page_size: int = 20) -> tuple[List[Dict], int]:
        """Get cases mentioning a specific article with pagination"""
        try:
            query = {"articles_mentioned": article}
            total = self.db.cases.count_documents(query)
            
            skip = (page - 1) * page_size
            cases = list(self.db.cases.find(query, {"_id": 0})
                        .sort("date_of_judgment", DESCENDING)
                        .skip(skip)
                        .limit(page_size))
            
            return cases, total
        except Exception as e:
            logger.error(f"Error fetching cases by article: {e}")
            return [], 0
    
    def get_cases_by_sections(self, section: str, page: int = 1, page_size: int = 20) -> tuple[List[Dict], int]:
        """Get cases mentioning a specific section with pagination"""
        try:
            query = {"sections_mentioned": section}
            total = self.db.cases.count_documents(query)
            
            skip = (page - 1) * page_size
            cases = list(self.db.cases.find(query, {"_id": 0})
                        .sort("date_of_judgment", DESCENDING)
                        .skip(skip)
                        .limit(page_size))
            
            return cases, total
        except Exception as e:
            logger.error(f"Error fetching cases by section: {e}")
            return [], 0