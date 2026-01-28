from typing import List, Dict, Optional
import numpy as np
import logging
from datetime import datetime

from services.embedding_service import EmbeddingService
from repositories.mongo_repository import MongoRepository
from repositories.elasticsearch_repository import ElasticsearchRepository
from repositories.vector_repository import VectorRepository

logger = logging.getLogger(__name__)

class SearchService:
    """
    Service for performing different types of searches:
    - Keyword search (BM25 via Elasticsearch)
    - Semantic search (Legal-BERT + FAISS)
    - Hybrid search (combination of both)
    """
    
    def __init__(
        self,
        mongo_repo: MongoRepository,
        es_repo: ElasticsearchRepository,
        vector_repo: VectorRepository
    ):
        self.mongo_repo = mongo_repo
        self.es_repo = es_repo
        self.vector_repo = vector_repo
        self.embedding_service = EmbeddingService()
        logger.info("SearchService initialized")
    
    def _apply_mongo_filters(self, filters: Dict) -> Dict:
        """Convert search filters to MongoDB query format"""
        mongo_query = {}
        
        if filters.get("category"):
            mongo_query["category"] = filters["category"]
        
        if filters.get("decision_outcome"):
            mongo_query["decision_outcome"] = filters["decision_outcome"]
        
        if filters.get("year_from") or filters.get("year_to"):
            year_query = {}
            if filters.get("year_from"):
                year_query["$gte"] = filters["year_from"]
            if filters.get("year_to"):
                year_query["$lte"] = filters["year_to"]
            mongo_query["year"] = year_query
        
        if filters.get("articles") and len(filters["articles"]) > 0:
            mongo_query["articles_mentioned"] = {"$in": filters["articles"]}
        
        if filters.get("sections") and len(filters["sections"]) > 0:
            mongo_query["sections_mentioned"] = {"$in": filters["sections"]}
        
        return mongo_query
    
    def _apply_es_filters(self, filters: Dict) -> List[Dict]:
        """Convert search filters to Elasticsearch filter clauses"""
        filter_clauses = []
        
        if filters.get("category"):
            filter_clauses.append({"term": {"category": filters["category"]}})
        
        if filters.get("decision_outcome"):
            filter_clauses.append({"term": {"decision_outcome": filters["decision_outcome"]}})
        
        if filters.get("year_from") or filters.get("year_to"):
            range_query = {}
            if filters.get("year_from"):
                range_query["gte"] = filters["year_from"]
            if filters.get("year_to"):
                range_query["lte"] = filters["year_to"]
            filter_clauses.append({"range": {"year": range_query}})
        
        if filters.get("articles") and len(filters["articles"]) > 0:
            filter_clauses.append({"terms": {"articles_mentioned": filters["articles"]}})
        
        if filters.get("sections") and len(filters["sections"]) > 0:
            filter_clauses.append({"terms": {"sections_mentioned": filters["sections"]}})
        
        return filter_clauses
    
    def _normalize_scores(self, scores: List[float]) -> List[float]:
        """Normalize scores to 0-1 range using min-max normalization"""
        if not scores or len(scores) == 0:
            return []
        
        scores_array = np.array(scores)
        min_score = scores_array.min()
        max_score = scores_array.max()
        
        if max_score == min_score:
            return [1.0] * len(scores)
        
        normalized = (scores_array - min_score) / (max_score - min_score)
        return normalized.tolist()
    
    def keyword_search(
        self,
        query: str,
        filters: Optional[Dict] = None,
        page: int = 1,
        page_size: int = 20
    ) -> Dict:
        """
        Perform BM25-based keyword search using Elasticsearch.
        Falls back to MongoDB text search if Elasticsearch is unavailable.
        
        Args:
            query: Search query string
            filters: Optional filters (category, year_from, year_to, decision_outcome, articles, sections)
            page: Page number (1-indexed)
            page_size: Results per page
            
        Returns:
            Dictionary with total count, page info, and results
        """
        try:
            logger.info(f"Keyword search: query='{query}', page={page}, page_size={page_size}")
            
            filters = filters or {}
            
            # Check if Elasticsearch has data
            try:
                es_count = self.es_repo.count_documents()
                use_elasticsearch = es_count > 0
            except:
                use_elasticsearch = False
                logger.warning("Elasticsearch unavailable, using MongoDB text search")
            
            if use_elasticsearch:
                # Use Elasticsearch for BM25 search
                from_value = (page - 1) * page_size
                
                # Build Elasticsearch query
                must_clauses = [{
                    "multi_match": {
                        "query": query,
                        "fields": [
                            "case_summary^2.0",
                            "judgment_summary^2.0",
                            "case_title^1.5",
                            "bench_judges",
                            "articles_mentioned",
                            "sections_mentioned"
                        ],
                        "type": "best_fields"
                    }
                }]
                
                # Apply filters
                filter_clauses = self._apply_es_filters(filters)
                
                # Build search body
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
                            "case_summary": {"number_of_fragments": 1, "fragment_size": 200},
                            "judgment_summary": {"number_of_fragments": 1, "fragment_size": 200},
                            "case_title": {}
                        },
                        "pre_tags": ["<em>"],
                        "post_tags": ["</em>"]
                    }
                }
                
                # Execute search
                response = self.es_repo.client.search(
                    index=self.es_repo.index_name,
                    body=search_body
                )
                
                # Format results
                results = []
                for hit in response["hits"]["hits"]:
                    source = hit["_source"]
                    
                    # Extract snippet from highlights or use case_summary
                    snippet = None
                    if "highlight" in hit:
                        if "case_summary" in hit["highlight"]:
                            snippet = hit["highlight"]["case_summary"][0]
                        elif "judgment_summary" in hit["highlight"]:
                            snippet = hit["highlight"]["judgment_summary"][0]
                    
                    if not snippet:
                        snippet = source.get("case_summary", "")[:200] + "..."
                    
                    # Convert datetime to string if needed
                    date_value = source.get("date_of_judgment", "")
                    if hasattr(date_value, 'isoformat'):
                        date_value = date_value.isoformat()
                    elif hasattr(date_value, 'strftime'):
                        date_value = date_value.strftime("%Y-%m-%d")
                    
                    result = {
                        "case_id": source["case_id"],
                        "case_title": source["case_title"],
                        "case_number": source.get("case_number", ""),
                        "date_of_judgment": str(date_value) if date_value else "",
                        "category": source.get("category", ""),
                        "decision_outcome": source.get("decision_outcome", ""),
                        "snippet": snippet,
                        "articles_mentioned": source.get("articles_mentioned", []),
                        "sections_mentioned": source.get("sections_mentioned", []),
                        "score": hit["_score"]
                    }
                    results.append(result)
                
                total = response["hits"]["total"]["value"]
            else:
                # Fallback to MongoDB text search
                mongo_filters = self._apply_mongo_filters(filters)
                cases, total = self.mongo_repo.text_search_cases(query, mongo_filters, page, page_size)
                
                # Format results
                results = []
                for case in cases:
                    snippet = case.get("case_summary", "")[:200] + "..."
                    
                    # Convert datetime to string if needed
                    date_value = case.get("date_of_judgment", "")
                    if hasattr(date_value, 'isoformat'):
                        date_value = date_value.isoformat()
                    elif hasattr(date_value, 'strftime'):
                        date_value = date_value.strftime("%Y-%m-%d")
                    
                    result = {
                        "case_id": case["case_id"],
                        "case_title": case["case_title"],
                        "case_number": case.get("case_number", ""),
                        "date_of_judgment": str(date_value) if date_value else "",
                        "category": case.get("category", ""),
                        "decision_outcome": case.get("decision_outcome", ""),
                        "snippet": snippet,
                        "articles_mentioned": case.get("articles_mentioned", []),
                        "sections_mentioned": case.get("sections_mentioned", []),
                        "score": case.get("score", 1.0)
                    }
                    results.append(result)
            
            logger.info(f"Keyword search found {total} results, returning page {page}")
            
            return {
                "total": total,
                "page": page,
                "page_size": page_size,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error in keyword search: {e}")
            raise
    
    def semantic_search(
        self,
        query_text: str,
        filters: Optional[Dict] = None,
        top_k: int = 20
    ) -> Dict:
        """
        Perform semantic search using Legal-BERT embeddings and FAISS.
        
        Args:
            query_text: Natural language description of the case
            filters: Optional filters
            top_k: Number of results to return
            
        Returns:
            Dictionary with total count and results
        """
        try:
            logger.info(f"Semantic search: query_text='{query_text[:50]}...', top_k={top_k}")
            
            filters = filters or {}
            
            # Generate query embedding
            query_embedding = self.embedding_service.encode_query(query_text)
            
            # Search in vector database
            vector_results = self.vector_repo.similarity_search(
                query_embedding.tolist(),
                top_k=top_k * 2,  # Get more results for filtering
                filters={}  # FAISS handles basic filters
            )
            
            # Get full case details from MongoDB and apply additional filters
            results = []
            mongo_filters = self._apply_mongo_filters(filters)
            
            for vector_result in vector_results:
                case_id = vector_result["case_id"]
                
                # Fetch full case details
                case = self.mongo_repo.get_case_by_id(case_id)
                if not case:
                    continue
                
                # Apply MongoDB filters
                if mongo_filters:
                    match = True
                    for key, value in mongo_filters.items():
                        if key == "year":
                            case_year = case.get("year", 0)
                            if "$gte" in value and case_year < value["$gte"]:
                                match = False
                                break
                            if "$lte" in value and case_year > value["$lte"]:
                                match = False
                                break
                        elif key == "articles_mentioned":
                            if not any(art in case.get("articles_mentioned", []) for art in value["$in"]):
                                match = False
                                break
                        elif key == "sections_mentioned":
                            if not any(sec in case.get("sections_mentioned", []) for sec in value["$in"]):
                                match = False
                                break
                        elif case.get(key) != value:
                            match = False
                            break
                    
                    if not match:
                        continue
                
                # Format result
                snippet = case.get("case_summary", "")[:200] + "..."
                
                # Convert datetime to string if needed
                date_value = case.get("date_of_judgment", "")
                if hasattr(date_value, 'isoformat'):
                    date_value = date_value.isoformat()
                elif hasattr(date_value, 'strftime'):
                    date_value = date_value.strftime("%Y-%m-%d")
                
                result = {
                    "case_id": case["case_id"],
                    "case_title": case["case_title"],
                    "case_number": case.get("case_number", ""),
                    "date_of_judgment": str(date_value) if date_value else "",
                    "category": case.get("category", ""),
                    "decision_outcome": case.get("decision_outcome", ""),
                    "snippet": snippet,
                    "articles_mentioned": case.get("articles_mentioned", []),
                    "sections_mentioned": case.get("sections_mentioned", []),
                    "score": vector_result["similarity_score"]
                }
                results.append(result)
                
                if len(results) >= top_k:
                    break
            
            logger.info(f"Semantic search found {len(results)} results")
            
            return {
                "total": len(results),
                "page": 1,
                "page_size": top_k,
                "results": results
            }
            
        except Exception as e:
            logger.error(f"Error in semantic search: {e}")
            raise
    
    def hybrid_search(
        self,
        query: str,
        filters: Optional[Dict] = None,
        top_k: int = 20
    ) -> Dict:
        """
        Perform hybrid search combining keyword (BM25) and semantic search.
        
        Args:
            query: Search query
            filters: Optional filters
            top_k: Number of results to return
            
        Returns:
            Dictionary with total count and results
        """
        try:
            logger.info(f"Hybrid search: query='{query}', top_k={top_k}")
            
            # Run both searches
            keyword_results = self.keyword_search(query, filters, page=1, page_size=50)
            semantic_results = self.semantic_search(query, filters, top_k=50)
            
            # Create case_id to result mapping
            case_scores = {}
            
            # Process keyword results
            keyword_scores = [r["score"] for r in keyword_results["results"]]
            normalized_keyword_scores = self._normalize_scores(keyword_scores)
            
            for i, result in enumerate(keyword_results["results"]):
                case_id = result["case_id"]
                case_scores[case_id] = {
                    "result": result,
                    "keyword_score": normalized_keyword_scores[i],
                    "semantic_score": 0.0
                }
            
            # Process semantic results
            semantic_scores = [r["score"] for r in semantic_results["results"]]
            normalized_semantic_scores = self._normalize_scores(semantic_scores)
            
            for i, result in enumerate(semantic_results["results"]):
                case_id = result["case_id"]
                if case_id in case_scores:
                    case_scores[case_id]["semantic_score"] = normalized_semantic_scores[i]
                else:
                    case_scores[case_id] = {
                        "result": result,
                        "keyword_score": 0.0,
                        "semantic_score": normalized_semantic_scores[i]
                    }
            
            # Combine scores with weights (0.4 keyword + 0.6 semantic)
            hybrid_results = []
            for case_id, data in case_scores.items():
                combined_score = (0.4 * data["keyword_score"]) + (0.6 * data["semantic_score"])
                result = data["result"].copy()
                result["score"] = combined_score
                result["keyword_score"] = data["keyword_score"]
                result["semantic_score"] = data["semantic_score"]
                hybrid_results.append(result)
            
            # Sort by combined score
            hybrid_results.sort(key=lambda x: x["score"], reverse=True)
            
            # Return top_k results
            final_results = hybrid_results[:top_k]
            
            logger.info(f"Hybrid search returning {len(final_results)} results")
            
            return {
                "total": len(final_results),
                "page": 1,
                "page_size": top_k,
                "results": final_results
            }
            
        except Exception as e:
            logger.error(f"Error in hybrid search: {e}")
            raise
