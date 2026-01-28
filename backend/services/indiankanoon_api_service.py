"""
IndianKanoon API Service for Legal Research Assistant

This service handles all interactions with the IndianKanoon API:
1. Execute search queries with filters
2. Fetch document fragments (cost-efficient)
3. Fetch full documents when needed
4. Track API costs
"""

import requests
import asyncio
import logging
import os
from typing import List, Dict, Optional, Any
from config import settings

logger = logging.getLogger(__name__)


class IndianKanoonAPIService:
    """
    Service for IndianKanoon API integration.
    Handles searches, document retrieval, and cost tracking.
    """
    
    BASE_URL = "https://api.indiankanoon.org"
    
    # Cost tracking (in Rupees)
    COSTS = {
        'search': 0.50,
        'document': 0.50,
        'fragment': 0.25
    }
    
    def __init__(self):
        self.api_token = settings.INDIANKANOON_API_TOKEN
        self.headers = {
            "Authorization": f"Token {self.api_token}",
            "Accept": "application/json"
        }
        self.total_cost = 0.0
        logger.info("IndianKanoonAPIService initialized")
    
    async def execute_search_plan(self, search_plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute IndianKanoon searches according to research plan.
        Returns organized results with cost tracking.
        
        Args:
            search_plan: Research plan with indiankanoon_searches list
            
        Returns:
            Dict with searches, cases_found, and total_cost
        """
        results = {
            'searches': [],
            'total_cost': 0,
            'cases_found': {}
        }
        
        searches = search_plan.get('indiankanoon_searches', [])
        if not searches:
            logger.warning("No IndianKanoon searches in plan")
            return results
        
        # Sort searches by priority
        sorted_searches = sorted(searches, key=lambda x: x.get('priority', 99))
        
        logger.info(f"Executing {len(sorted_searches)} IndianKanoon searches")
        
        for search_config in sorted_searches:
            try:
                search_result = await self._execute_single_search(search_config)
                results['searches'].append(search_result)
                results['total_cost'] += search_result.get('cost', 0)
                
                # Track unique cases found
                for case in search_result.get('cases', []):
                    tid = case.get('tid')
                    if tid and tid not in results['cases_found']:
                        results['cases_found'][tid] = case
                        
            except Exception as e:
                logger.error(f"Error executing search: {e}")
                results['searches'].append({
                    'query': search_config.get('query', ''),
                    'error': str(e),
                    'cases': [],
                    'cost': self.COSTS['search']
                })
        
        logger.info(f"Found {len(results['cases_found'])} unique cases, total cost: Rs. {results['total_cost']}")
        return results
    
    async def _execute_single_search(self, search_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single search with proper error handling and cost tracking.
        
        Args:
            search_config: Search configuration with query, filters, max_results
            
        Returns:
            Search result with cases and metadata
        """
        query = search_config.get('query', '')
        filters = search_config.get('filters', {})
        max_results = search_config.get('max_results', 10)
        
        logger.info(f"Searching IndianKanoon: '{query[:50]}...'")
        
        # Build query parameters
        params = {
            'formInput': query,
            'pagenum': 0
        }
        
        # Add filters
        if filters.get('doctypes'):
            params['doctypes'] = filters['doctypes']
        if filters.get('fromdate'):
            params['fromdate'] = filters['fromdate']
        if filters.get('todate'):
            params['todate'] = filters['todate']
        
        try:
            # IndianKanoon requires POST method for search API
            response = requests.post(
                f"{self.BASE_URL}/search/",
                params=params,
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            search_cost = self.COSTS['search']
            self.total_cost += search_cost
            
            # Process results
            cases = []
            for doc in data.get('docs', [])[:max_results]:
                case_data = {
                    'tid': doc.get('tid'),
                    'title': doc.get('title', 'Untitled'),
                    'snippet': doc.get('headline', ''),
                    'docsource': doc.get('docsource', ''),
                    'docsize': doc.get('docsize', 0),
                    'publishdate': doc.get('publishdate', ''),
                    'url': f"https://indiankanoon.org/doc/{doc.get('tid')}/"
                }
                cases.append(case_data)
            
            logger.info(f"Search returned {len(cases)} cases (total found: {data.get('total', 0)})")
            
            return {
                'query': query,
                'cases': cases,
                'total_found': data.get('total', 0),
                'cost': search_cost,
                'filters_used': filters
            }
            
        except requests.exceptions.Timeout:
            logger.error(f"Search timeout for query: {query}")
            return {
                'query': query,
                'cases': [],
                'error': 'Request timed out',
                'cost': self.COSTS['search']
            }
        except requests.exceptions.RequestException as e:
            logger.error(f"Search request error: {e}")
            return {
                'query': query,
                'cases': [],
                'error': str(e),
                'cost': self.COSTS['search']
            }
        except Exception as e:
            logger.error(f"Unexpected search error: {e}")
            return {
                'query': query,
                'cases': [],
                'error': str(e),
                'cost': self.COSTS['search']
            }
    
    async def fetch_case_content(
        self,
        case_tid: str,
        query: str,
        prefer_fragments: bool = True,
        doc_size: Optional[int] = None
    ) -> Dict[str, Any]:
        """
        Intelligently fetch case content: fragments vs full document.
        
        Decision matrix:
        - Prefer fragments if query is specific and doc is large
        - Use full doc if doc is small or comprehensive analysis needed
        
        Args:
            case_tid: Case document ID
            query: Search query for fragment extraction
            prefer_fragments: Whether to prefer fragments over full doc
            doc_size: Document size in bytes
            
        Returns:
            Case content with metadata
        """
        # Decision: fragments or full doc?
        use_fragments = prefer_fragments
        
        # Small documents - get full text (under 10KB)
        if doc_size and doc_size < 10000:
            use_fragments = False
        
        if use_fragments:
            return await self._fetch_fragments(case_tid, query)
        else:
            return await self._fetch_full_document(case_tid)
    
    async def _fetch_fragments(self, case_tid: str, query: str) -> Dict[str, Any]:
        """
        Fetch document fragments - more cost efficient.
        Cost: Rs. 0.25
        
        Args:
            case_tid: Case document ID
            query: Query for relevant fragment extraction
            
        Returns:
            Fragment content with metadata
        """
        logger.info(f"Fetching fragments for case {case_tid}")
        
        params = {'formInput': query}
        
        try:
            # IndianKanoon requires POST method
            response = requests.post(
                f"{self.BASE_URL}/docfragment/{case_tid}/",
                params=params,
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            fragment_cost = self.COSTS['fragment']
            self.total_cost += fragment_cost
            
            return {
                'tid': case_tid,
                'title': data.get('title', ''),
                'content': data.get('headline', ''),
                'content_type': 'fragments',
                'url': f"https://indiankanoon.org/doc/{case_tid}/",
                'cost': fragment_cost
            }
            
        except Exception as e:
            logger.error(f"Error fetching fragments for {case_tid}: {e}")
            return {
                'tid': case_tid,
                'error': str(e),
                'content_type': 'fragments',
                'cost': self.COSTS['fragment']
            }
    
    async def _fetch_full_document(self, case_tid: str) -> Dict[str, Any]:
        """
        Fetch full document - use sparingly.
        Cost: Rs. 0.50
        
        Args:
            case_tid: Case document ID
            
        Returns:
            Full document content with metadata
        """
        logger.info(f"Fetching full document for case {case_tid}")
        
        params = {
            'maxcites': 5,
            'maxcitedby': 5
        }
        
        try:
            # IndianKanoon requires POST method
            response = requests.post(
                f"{self.BASE_URL}/doc/{case_tid}/",
                params=params,
                headers=self.headers,
                timeout=30
            )
            response.raise_for_status()
            data = response.json()
            
            doc_cost = self.COSTS['document']
            self.total_cost += doc_cost
            
            return {
                'tid': case_tid,
                'title': data.get('title', ''),
                'content': data.get('doc', ''),
                'citations': data.get('citeList', []),
                'cited_by': data.get('citedbyList', []),
                'content_type': 'full_document',
                'url': f"https://indiankanoon.org/doc/{case_tid}/",
                'cost': doc_cost
            }
            
        except Exception as e:
            logger.error(f"Error fetching full document for {case_tid}: {e}")
            return {
                'tid': case_tid,
                'error': str(e),
                'content_type': 'full_document',
                'cost': self.COSTS['document']
            }
    
    async def fetch_top_cases_content(
        self,
        cases: List[Dict],
        query: str,
        top_n: int = 5
    ) -> Dict[str, Any]:
        """
        Fetch content for top N most relevant cases.
        Uses asyncio for parallel fetching (performance optimization).
        
        Args:
            cases: List of case metadata dicts
            query: Query for fragment extraction
            top_n: Number of top cases to fetch
            
        Returns:
            Dict with cases content and total cost
        """
        top_cases = cases[:top_n]
        
        if not top_cases:
            return {'cases': [], 'total_cost': 0}
        
        logger.info(f"Fetching content for top {len(top_cases)} cases")
        
        # Create tasks for parallel fetching
        tasks = [
            self.fetch_case_content(
                case.get('tid'),
                query,
                prefer_fragments=True,
                doc_size=case.get('docsize')
            )
            for case in top_cases
            if case.get('tid')
        ]
        
        # Execute in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        fetched_cases = []
        total_cost = 0
        
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"Error fetching case: {result}")
                continue
            if isinstance(result, dict):
                fetched_cases.append(result)
                total_cost += result.get('cost', 0)
        
        logger.info(f"Fetched {len(fetched_cases)} cases, cost: Rs. {total_cost}")
        
        return {
            'cases': fetched_cases,
            'total_cost': total_cost
        }
    
    def get_total_cost(self) -> float:
        """Get total API cost incurred so far."""
        return self.total_cost
    
    def reset_cost_tracking(self):
        """Reset cost tracking for new session."""
        self.total_cost = 0.0
