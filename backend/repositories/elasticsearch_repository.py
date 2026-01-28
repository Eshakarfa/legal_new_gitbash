from elasticsearch import Elasticsearch
from typing import List, Dict, Optional
from config import settings
import logging

logger = logging.getLogger(__name__)

class ElasticsearchRepository:
    def __init__(self):
        self.client = None
        self.index_name = "cases_index"
    
    def connect(self) -> bool:
        """Establish Elasticsearch connection"""
        try:
            self.client = Elasticsearch([settings.ELASTICSEARCH_URL])
            if self.client.ping():
                logger.info(f"Connected to Elasticsearch: {settings.ELASTICSEARCH_URL}")
                return True
            else:
                logger.error("Failed to ping Elasticsearch")
                return False
        except Exception as e:
            logger.error(f"Elasticsearch connection error: {e}")
            return False
    
    def disconnect(self):
        """Close Elasticsearch connection"""
        if self.client:
            self.client.close()
            logger.info("Elasticsearch connection closed")
    
    def create_index(self) -> bool:
        """Create cases index with proper mapping"""
        try:
            # Delete index if exists
            if self.client.indices.exists(index=self.index_name):
                self.client.indices.delete(index=self.index_name)
                logger.info(f"Deleted existing index: {self.index_name}")
            
            # Create index with mapping
            mapping = {
                "mappings": {
                    "properties": {
                        "case_id": {"type": "keyword"},
                        "case_title": {"type": "text", "analyzer": "english"},
                        "case_number": {"type": "keyword"},
                        "date_of_judgment": {"type": "date"},
                        "bench_judges": {"type": "text"},
                        "bench_size": {"type": "integer"},
                        "case_type": {"type": "keyword"},
                        "category": {"type": "keyword"},
                        "case_summary": {"type": "text", "analyzer": "english"},
                        "judgment_summary": {"type": "text", "analyzer": "english"},
                        "articles_mentioned": {"type": "keyword"},
                        "sections_mentioned": {"type": "keyword"},
                        "acts_mentioned": {"type": "keyword"},
                        "decision_outcome": {"type": "keyword"},
                        "year": {"type": "integer"},
                        "indian_kanoon_url": {"type": "keyword"},
                        "citations": {"type": "keyword"}
                    }
                },
                "settings": {
                    "number_of_shards": 1,
                    "number_of_replicas": 0
                }
            }
            
            self.client.indices.create(index=self.index_name, body=mapping)
            logger.info(f"Created index: {self.index_name}")
            return True
        except Exception as e:
            logger.error(f"Error creating index: {e}")
            return False
    
    def index_case(self, case_doc: Dict) -> bool:
        """Index a single case document"""
        try:
            self.client.index(
                index=self.index_name,
                id=case_doc["case_id"],
                body=case_doc
            )
            return True
        except Exception as e:
            logger.error(f"Error indexing case {case_doc.get('case_id')}: {e}")
            return False
    
    def index_cases_bulk(self, cases: List[Dict]) -> int:
        """Index multiple cases in bulk"""
        try:
            from elasticsearch.helpers import bulk
            
            actions = [
                {
                    "_index": self.index_name,
                    "_id": case["case_id"],
                    "_source": case
                }
                for case in cases
            ]
            
            success, failed = bulk(self.client, actions, raise_on_error=False)
            logger.info(f"Bulk indexed {success} cases, {failed} failed")
            return success
        except Exception as e:
            logger.error(f"Error in bulk indexing: {e}")
            return 0
    
    def keyword_search(self, query: str, filters: Dict = {}, page: int = 1, page_size: int = 10) -> List[Dict]:
        """BM25 keyword search with filters"""
        try:
            from_value = (page - 1) * page_size
            
            # Build query
            must_clauses = [{
                "multi_match": {
                    "query": query,
                    "fields": [
                        "case_title^3",
                        "case_summary^2",
                        "judgment_summary^2",
                        "bench_judges",
                        "articles_mentioned",
                        "sections_mentioned"
                    ],
                    "type": "best_fields"
                }
            }]
            
            # Add filters
            filter_clauses = []
            if filters.get("category"):
                filter_clauses.append({"term": {"category": filters["category"]}})
            if filters.get("decision_outcome"):
                filter_clauses.append({"term": {"decision_outcome": filters["decision_outcome"]}})
            if filters.get("year"):
                filter_clauses.append({"term": {"year": filters["year"]}})
            
            search_body = {
                "query": {
                    "bool": {
                        "must": must_clauses,
                        "filter": filter_clauses
                    }
                },
                "from": from_value,
                "size": page_size,
                "highlight": {
                    "fields": {
                        "case_title": {},
                        "case_summary": {},
                        "judgment_summary": {}
                    }
                }
            }
            
            response = self.client.search(index=self.index_name, body=search_body)
            
            # Format results
            results = []
            for hit in response["hits"]["hits"]:
                result = hit["_source"]
                result["score"] = hit["_score"]
                if "highlight" in hit:
                    result["highlights"] = hit["highlight"]
                results.append(result)
            
            return results
        except Exception as e:
            logger.error(f"Error in keyword search: {e}")
            return []
    
    def count_documents(self) -> int:
        """Count total documents in index"""
        try:
            count = self.client.count(index=self.index_name)
            return count["count"]
        except Exception as e:
            logger.error(f"Error counting documents: {e}")
            return 0
    
    def get_search_results(self, query: str, filters: Dict = {}) -> List[Dict]:
        """Simplified search with formatted results"""
        return self.keyword_search(query, filters)