"""
Legal Research Orchestrator for Legal Research Assistant

This is the main orchestrator that coordinates the 4-phase research process:
1. Understanding - Process files with Gemini multimodal
2. Planning - Create research strategy  
3. Execution - Run IndianKanoon and Web research in parallel
4. Synthesis - Generate comprehensive report
"""

import asyncio
import logging
import uuid
from datetime import datetime
from typing import List, Dict, Optional, Any

from services.gemini_multimodal_service import GeminiMultimodalService
from services.indiankanoon_api_service import IndianKanoonAPIService
from services.gemini_grounding_service import GeminiGroundingService
from services.research_synthesis_service import ResearchSynthesisService

logger = logging.getLogger(__name__)


class LegalResearchOrchestrator:
    """
    Main orchestrator for 4-phase legal research.
    Coordinates all services and manages the research pipeline.
    """
    
    # Store research sessions for follow-up chat
    _sessions: Dict[str, Dict] = {}
    
    def __init__(self):
        self.gemini_service = GeminiMultimodalService()
        self.ik_service = IndianKanoonAPIService()
        self.grounding_service = GeminiGroundingService()
        self.synthesis_service = ResearchSynthesisService()
        
        logger.info("LegalResearchOrchestrator initialized")
    
    async def conduct_research(
        self,
        query: str,
        case_context: Optional[str] = None,
        file_paths: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Execute 4-phase research process.
        
        Args:
            query: User's research query
            case_context: Optional additional context
            file_paths: Optional list of file paths to process
            
        Returns:
            Complete research result with report, metadata, and sources
        """
        # Generate session ID for follow-up chat
        session_id = str(uuid.uuid4())
        
        research_metadata = {
            'session_id': session_id,
            'query': query,
            'timestamp': datetime.now().isoformat(),
            'phases_completed': [],
            'total_cost': 0,
            'errors': []
        }
        
        logger.info(f"Starting research session {session_id} for query: {query[:100]}...")
        
        try:
            # ═══════════════════════════════════════════════════════
            # PHASE 1: UNDERSTANDING
            # ═══════════════════════════════════════════════════════
            
            logger.info("🔍 Phase 1: Understanding user query and documents...")
            
            file_analysis = None
            if file_paths:
                try:
                    file_analysis = await self.gemini_service.process_uploaded_files(file_paths)
                    research_metadata['files_processed'] = len(file_paths)
                    logger.info(f"Processed {len(file_paths)} files")
                except Exception as e:
                    logger.error(f"Error processing files: {e}")
                    research_metadata['errors'].append(f"File processing: {str(e)}")
            
            research_metadata['phases_completed'].append('understanding')
            
            # ═══════════════════════════════════════════════════════
            # PHASE 2: PLANNING
            # ═══════════════════════════════════════════════════════
            
            logger.info("📋 Phase 2: Creating research plan...")
            
            try:
                research_plan = await self.gemini_service.create_research_plan(
                    query=query,
                    case_context=case_context,
                    file_analysis=file_analysis
                )
            except Exception as e:
                logger.error(f"Error creating research plan: {e}")
                research_metadata['errors'].append(f"Planning: {str(e)}")
                # Use fallback plan
                research_plan = self.gemini_service._create_fallback_plan(query)
            
            research_metadata['phases_completed'].append('planning')
            research_metadata['plan_summary'] = {
                'legal_issues': len(research_plan.get('legal_issues', [])),
                'ik_searches_planned': len(research_plan.get('indiankanoon_searches', [])),
                'web_topics_planned': len(research_plan.get('web_research_topics', []))
            }
            
            # ═══════════════════════════════════════════════════════
            # PHASE 3: EXECUTION (Parallel)
            # ═══════════════════════════════════════════════════════
            
            logger.info("⚡ Phase 3: Executing research (parallel)...")
            
            # Execute IndianKanoon and Web research in parallel
            ik_task = self._execute_indiankanoon_research(research_plan, query)
            web_task = self._execute_web_research(research_plan, query)
            
            ik_results, web_results = await asyncio.gather(
                ik_task, 
                web_task,
                return_exceptions=True
            )
            
            # Handle exceptions from parallel execution
            if isinstance(ik_results, Exception):
                logger.error(f"IndianKanoon research failed: {ik_results}")
                research_metadata['errors'].append(f"IndianKanoon: {str(ik_results)}")
                ik_results = {'searches': [], 'cases_found': {}, 'top_cases_content': [], 'total_cost': 0}
            
            if isinstance(web_results, Exception):
                logger.error(f"Web research failed: {web_results}")
                research_metadata['errors'].append(f"Web research: {str(web_results)}")
                web_results = {'findings': '', 'verified_sources': [], 'flagged_sources': []}
            
            research_metadata['phases_completed'].append('execution')
            research_metadata['total_cost'] = ik_results.get('total_cost', 0)
            research_metadata['sources_found'] = {
                'indiankanoon_cases': len(ik_results.get('cases_found', {})),
                'web_sources': len(web_results.get('verified_sources', []))
            }
            
            # ═══════════════════════════════════════════════════════
            # PHASE 4: SYNTHESIS
            # ═══════════════════════════════════════════════════════
            
            logger.info("📝 Phase 4: Synthesizing comprehensive report...")
            
            try:
                report = await self.synthesis_service.synthesize_report(
                    query=query,
                    research_plan=research_plan,
                    file_analysis=file_analysis,
                    ik_results=ik_results,
                    web_results=web_results
                )
            except Exception as e:
                logger.error(f"Error synthesizing report: {e}")
                research_metadata['errors'].append(f"Synthesis: {str(e)}")
                report = {'markdown': f"# Research Report\n\nError generating report: {str(e)}"}
            
            research_metadata['phases_completed'].append('synthesis')
            
            # Prepare final result
            result = {
                'session_id': session_id,
                'report_markdown': report.get('markdown', ''),
                'metadata': research_metadata,
                'sources': {
                    'indiankanoon_cases': list(ik_results.get('cases_found', {}).values()),
                    'web_sources': web_results.get('verified_sources', []),
                    'flagged_sources': web_results.get('flagged_sources', [])
                },
                'research_plan': research_plan
            }
            
            # Store session for follow-up chat
            self._sessions[session_id] = {
                'query': query,
                'case_context': case_context,
                'file_analysis': file_analysis,
                'research_plan': research_plan,
                'ik_results': ik_results,
                'web_results': web_results,
                'report': report,
                'chat_history': [],
                'created_at': datetime.now().isoformat()
            }
            
            logger.info(f"Research completed. Session {session_id} stored for follow-up chat.")
            
            return result
            
        except Exception as e:
            logger.error(f"Critical error in research orchestration: {e}")
            return {
                'session_id': session_id,
                'report_markdown': f"# Research Error\n\nA critical error occurred: {str(e)}",
                'metadata': research_metadata,
                'sources': {'indiankanoon_cases': [], 'web_sources': [], 'flagged_sources': []},
                'research_plan': {},
                'error': str(e)
            }
    
    async def _execute_indiankanoon_research(
        self,
        research_plan: Dict,
        query: str
    ) -> Dict[str, Any]:
        """Execute IndianKanoon research phase."""
        logger.info("Executing IndianKanoon research...")
        
        # Execute searches
        search_results = await self.ik_service.execute_search_plan(research_plan)
        
        # Fetch content for top cases
        all_cases = list(search_results.get('cases_found', {}).values())
        
        # Prioritize and fetch content
        top_cases_content = await self.ik_service.fetch_top_cases_content(
            all_cases,
            query,
            top_n=5  # Fetch detailed content for top 5
        )
        
        return {
            'searches': search_results.get('searches', []),
            'cases_found': search_results.get('cases_found', {}),
            'top_cases_content': top_cases_content.get('cases', []),
            'total_cost': search_results.get('total_cost', 0) + top_cases_content.get('total_cost', 0)
        }
    
    async def _execute_web_research(
        self,
        research_plan: Dict,
        query: str
    ) -> Dict[str, Any]:
        """Execute web research phase."""
        logger.info("Executing web research...")
        
        return await self.grounding_service.conduct_web_research(
            research_plan,
            query
        )
    
    @classmethod
    def get_session(cls, session_id: str) -> Optional[Dict]:
        """Get stored session for follow-up chat."""
        return cls._sessions.get(session_id)
    
    @classmethod
    def update_session_chat_history(cls, session_id: str, chat_history: List[Dict]):
        """Update chat history for a session."""
        if session_id in cls._sessions:
            cls._sessions[session_id]['chat_history'] = chat_history
    
    @classmethod
    def cleanup_old_sessions(cls, max_age_hours: int = 24):
        """Clean up sessions older than specified hours."""
        now = datetime.now()
        to_delete = []
        
        for session_id, session in cls._sessions.items():
            created_at = datetime.fromisoformat(session.get('created_at', now.isoformat()))
            age_hours = (now - created_at).total_seconds() / 3600
            if age_hours > max_age_hours:
                to_delete.append(session_id)
        
        for session_id in to_delete:
            del cls._sessions[session_id]
            logger.info(f"Cleaned up old session: {session_id}")
