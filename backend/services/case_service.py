from typing import List, Dict, Optional
import logging
from datetime import datetime

from repositories.mongo_repository import MongoRepository
from repositories.vector_repository import VectorRepository

logger = logging.getLogger(__name__)

class CaseService:
    """
    Service for case-related operations:
    - Get case details
    - Find related cases using semantic similarity
    - Get cases by provision (Articles/Sections)
    - Get case statistics
    """
    
    def __init__(self, mongo_repo: MongoRepository, vector_repo: VectorRepository):
        self.mongo_repo = mongo_repo
        self.vector_repo = vector_repo
        logger.info("CaseService initialized")
    
    def get_case_by_id(self, case_id: str) -> Optional[Dict]:
        """
        Retrieve complete details of a single case.
        
        Args:
            case_id: Unique case identifier
            
        Returns:
            Complete case document with all fields, or None if not found
        """
        try:
            logger.info(f"Fetching case details for: {case_id}")
            case = self.mongo_repo.get_case_by_id(case_id)
            
            if not case:
                logger.warning(f"Case not found: {case_id}")
                return None
            
            # Convert datetime to string if needed
            if "date_of_judgment" in case:
                date_value = case["date_of_judgment"]
                if date_value is None:
                    case["date_of_judgment"] = ""
                elif hasattr(date_value, 'isoformat'):
                    case["date_of_judgment"] = date_value.isoformat()
                elif hasattr(date_value, 'strftime'):
                    case["date_of_judgment"] = date_value.strftime("%Y-%m-%d")
                else:
                    case["date_of_judgment"] = str(date_value) if date_value else ""
            
            logger.info(f"Successfully fetched case: {case_id}")
            return case
            
        except Exception as e:
            logger.error(f"Error fetching case {case_id}: {e}")
            raise
    
    def get_related_cases(
        self,
        case_id: str,
        top_k: int = 10,
        exclude_self: bool = True
    ) -> List[Dict]:
        """
        Find semantically similar cases using vector similarity.
        
        Args:
            case_id: The current case ID
            top_k: Number of related cases to return (default 10)
            exclude_self: Whether to exclude the current case from results (default True)
            
        Returns:
            List of related cases with similarity scores
        """
        try:
            logger.info(f"Finding related cases for: {case_id}, top_k={top_k}")
            
            # Get the embedding vector for the given case_id
            query_vector = self.vector_repo.get_vector_by_id(case_id)
            
            if query_vector is None:
                logger.warning(f"No embedding found for case: {case_id}")
                return []
            
            # Use vector similarity search to find similar cases
            # Request more results to account for filtering
            similar_cases = self.vector_repo.similarity_search(
                query_vector,
                top_k=top_k + 5 if exclude_self else top_k
            )
            
            # Exclude the current case if requested
            if exclude_self:
                similar_cases = [c for c in similar_cases if c["case_id"] != case_id]
            
            # Limit to top_k results
            similar_cases = similar_cases[:top_k]
            
            # Fetch full case metadata from MongoDB for all related case_ids
            related_cases = []
            for sim_case in similar_cases:
                case = self.mongo_repo.get_case_by_id(sim_case["case_id"])
                if not case:
                    continue
                
                # Convert datetime to string
                date_value = case.get("date_of_judgment", "")
                if hasattr(date_value, 'isoformat'):
                    date_value = date_value.isoformat()
                elif hasattr(date_value, 'strftime'):
                    date_value = date_value.strftime("%Y-%m-%d")
                
                # Create snippet from case_summary (first 200 characters)
                snippet = case.get("case_summary", "")[:200]
                if len(case.get("case_summary", "")) > 200:
                    snippet += "..."
                
                related_case = {
                    "case_id": case["case_id"],
                    "case_title": case.get("case_title", ""),
                    "case_number": case.get("case_number", ""),
                    "date_of_judgment": str(date_value) if date_value else "",
                    "category": case.get("category", ""),
                    "decision_outcome": case.get("decision_outcome", ""),
                    "snippet": snippet,
                    "articles_mentioned": case.get("articles_mentioned", []),
                    "sections_mentioned": case.get("sections_mentioned", []),
                    "similarity_score": sim_case["similarity_score"]
                }
                related_cases.append(related_case)
            
            logger.info(f"Found {len(related_cases)} related cases for {case_id}")
            return related_cases
            
        except Exception as e:
            logger.error(f"Error finding related cases for {case_id}: {e}")
            raise
    
    def get_cases_by_provision(
        self,
        provision_type: str,
        provision_value: str,
        page: int = 1,
        page_size: int = 20
    ) -> Dict:
        """
        Find all cases that mention a specific Article or Section.
        
        Args:
            provision_type: Either "article" or "section"
            provision_value: The specific provision (e.g., "Article 21", "Section 302 IPC")
            page: Page number (1-indexed)
            page_size: Results per page
            
        Returns:
            Dictionary with provision info, total count, and paginated cases
        """
        try:
            logger.info(f"Fetching cases by {provision_type}: {provision_value}, page={page}")
            
            # Validate provision_type
            if provision_type not in ["article", "section"]:
                raise ValueError(f"Invalid provision_type: {provision_type}. Must be 'article' or 'section'")
            
            # Query MongoDB based on provision type
            if provision_type == "article":
                cases, total = self.mongo_repo.get_cases_by_articles(provision_value, page, page_size)
            else:  # section
                cases, total = self.mongo_repo.get_cases_by_sections(provision_value, page, page_size)
            
            # Format cases - convert datetime objects to strings
            formatted_cases = []
            for case in cases:
                # Convert datetime to string
                date_value = case.get("date_of_judgment", "")
                if hasattr(date_value, 'isoformat'):
                    case["date_of_judgment"] = date_value.isoformat()
                elif hasattr(date_value, 'strftime'):
                    case["date_of_judgment"] = date_value.strftime("%Y-%m-%d")
                
                formatted_cases.append(case)
            
            result = {
                "provision": provision_value,
                "provision_type": provision_type,
                "total": total,
                "page": page,
                "page_size": page_size,
                "cases": formatted_cases
            }
            
            logger.info(f"Found {total} cases mentioning {provision_value}")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching cases by provision: {e}")
            raise
    
    def get_case_statistics(self, case_id: str) -> Dict:
        """
        Generate basic statistics about a case.
        
        Args:
            case_id: Case identifier
            
        Returns:
            Statistics object with counts and insights
        """
        try:
            logger.info(f"Generating statistics for case: {case_id}")
            
            case = self.mongo_repo.get_case_by_id(case_id)
            if not case:
                return {}
            
            statistics = {
                "case_id": case_id,
                "total_articles_mentioned": len(case.get("articles_mentioned", [])),
                "total_sections_mentioned": len(case.get("sections_mentioned", [])),
                "total_acts_mentioned": len(case.get("acts_mentioned", [])),
                "bench_size": case.get("bench_size", 0),
                "category": case.get("category", ""),
                "outcome": case.get("decision_outcome", "")
            }
            
            # Count how many other cases cite the same articles
            article_citations = {}
            for article in case.get("articles_mentioned", []):
                count = self.mongo_repo.count_cases({"articles_mentioned": article})
                article_citations[article] = count - 1  # Exclude current case
            
            statistics["article_citation_counts"] = article_citations
            
            # Find most cited article in this case
            if article_citations:
                most_cited = max(article_citations.items(), key=lambda x: x[1])
                statistics["most_cited_article"] = {
                    "article": most_cited[0],
                    "cited_in_cases": most_cited[1]
                }
            
            logger.info(f"Generated statistics for {case_id}")
            return statistics
            
        except Exception as e:
            logger.error(f"Error generating statistics for {case_id}: {e}")
            raise
    
    def get_all_articles_with_counts(self) -> List[Dict]:
        """Get all unique articles with case counts"""
        try:
            articles = self.mongo_repo.get_unique_articles_with_counts()
            logger.info(f"Retrieved {len(articles)} unique articles")
            return articles
        except Exception as e:
            logger.error(f"Error getting articles: {e}")
            raise
    
    def get_all_sections_with_counts(self) -> List[Dict]:
        """Get all unique sections with case counts"""
        try:
            sections = self.mongo_repo.get_unique_sections_with_counts()
            logger.info(f"Retrieved {len(sections)} unique sections")
            return sections
        except Exception as e:
            logger.error(f"Error getting sections: {e}")
            raise
