"""
Gemini Grounding Service for Legal Research Assistant

This service conducts web research using Gemini's grounding feature:
1. Execute web searches with domain restrictions
2. Extract and verify grounding sources
3. Return findings with verified/flagged sources
"""

import google.generativeai as genai
import logging
from typing import List, Dict, Any, Tuple
from urllib.parse import urlparse
from config import settings
from utils.gemini_rate_limiter import rate_limiter

logger = logging.getLogger(__name__)


class GeminiGroundingService:
    """
    Service for web research using Gemini grounding.
    Restricts searches to trusted legal domains.
    Uses Gemini 2.5 Pro via Google AI Studio.
    """
    
    # Trusted domains for legal research
    TRUSTED_DOMAINS = [
        'indiankanoon.org',
        'sci.gov.in',
        'legislative.gov.in',
        'egazette.nic.in',
        '.gov.in',
        'manupatra.com',
        'scconline.com',
        'livelaw.in',
        'barandbench.com'
    ]
    
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model_name = 'gemini-2.5-flash-lite'
        
        # Model with grounding tool
        try:
            self.model = genai.GenerativeModel(
                self.model_name,
                tools=[{
                    'google_search_retrieval': {
                        'dynamic_retrieval_config': {
                            'mode': 'MODE_DYNAMIC',
                            'dynamic_threshold': 0.7
                        }
                    }
                }]
            )
            logger.info(f"GeminiGroundingService initialized with {self.model_name} and grounding support")
        except Exception as e:
            logger.warning(f"Grounding config error (falling back to standard model init): {e}")
            self.model = genai.GenerativeModel(self.model_name)
    
    async def conduct_web_research(
        self,
        research_plan: Dict[str, Any],
        query: str
    ) -> Dict[str, Any]:
        """
        Conduct web research according to plan.
        Uses Gemini Grounding with domain restrictions.
        """
        # Extract web research topics from plan
        topics = research_plan.get('web_research_topics', [])
        statutory_provisions = research_plan.get('statutory_provisions_to_research', [])
        
        logger.info(f"Conducting web research: {len(topics)} topics, {len(statutory_provisions)} provisions")
        
        # Build comprehensive research prompt
        topics_text = self._format_topics(topics)
        provisions_text = self._format_provisions(statutory_provisions)
        
        research_prompt = f"""
You are conducting legal research on Indian law. Use web search to find authoritative information.

CRITICAL DOMAIN RESTRICTIONS - Prioritize these trusted sources:
✓ indiankanoon.org - Indian case law
✓ sci.gov.in - Supreme Court of India official
✓ legislative.gov.in - Indian legislation
✓ egazette.nic.in - Official gazette
✓ *.gov.in - Government websites
✓ manupatra.com - Legal database
✓ scconline.com - Legal database
✓ livelaw.in - Legal news
✓ barandbench.com - Legal news

✗ Avoid: Wikipedia, general blogs, non-Indian law sites

USER'S ORIGINAL QUERY: {query}

RESEARCH TOPICS TO EXPLORE:
{topics_text}

STATUTORY PROVISIONS TO RESEARCH:
{provisions_text}

For each topic:
1. Search for authoritative information from trusted legal sources
2. Find recent developments, amendments, legal interpretations
3. Cite specific sources with URLs whenever possible
4. Provide relevant excerpts and summaries

Structure your response as:

## Legal Framework
[Constitutional and statutory provisions relevant to the query]

## Recent Developments
[Recent amendments, judgments, or legal news]

## Key Legal Principles
[Important doctrines, interpretations, and precedents]

## Additional Resources
[Links and references to authoritative sources]

Provide comprehensive findings with proper citations.
"""
        
        try:
            # Rate limit before generation
            await rate_limiter.acquire()
            
            response = self.model.generate_content(
                research_prompt,
                generation_config={
                    'temperature': 0.2,
                    'max_output_tokens': 4096
                }
            )
            
            # Extract grounding sources
            grounding_sources = self._extract_grounding_metadata(response)
            
            # Verify sources are from trusted domains
            verified_sources, flagged_sources = self._verify_sources(grounding_sources)
            
            findings = response.text if response.text else "No findings available."
            
            logger.info(f"Web research completed: {len(verified_sources)} verified, {len(flagged_sources)} flagged sources")
            
            return {
                'findings': findings,
                'verified_sources': verified_sources,
                'flagged_sources': flagged_sources,
                'total_sources': len(grounding_sources)
            }
            
        except Exception as e:
            logger.error(f"Error in web research: {e}")
            return {
                'findings': f"Web research encountered an error: {str(e)}",
                'verified_sources': [],
                'flagged_sources': [],
                'total_sources': 0,
                'error': str(e)
            }
    
    def _format_topics(self, topics: List[Dict]) -> str:
        """Format research topics for prompt."""
        if not topics:
            return "No specific topics provided."
        
        formatted = []
        for i, topic in enumerate(topics, 1):
            topic_str = topic.get('topic', '') if isinstance(topic, dict) else str(topic)
            sources = topic.get('sources', []) if isinstance(topic, dict) else []
            sources_str = f" (sources: {', '.join(sources)})" if sources else ""
            formatted.append(f"{i}. {topic_str}{sources_str}")
        
        return '\n'.join(formatted)
    
    def _format_provisions(self, provisions: List[str]) -> str:
        """Format statutory provisions for prompt."""
        if not provisions:
            return "No specific provisions to research."
        
        return '\n'.join(f"- {p}" for p in provisions)
    
    def _extract_grounding_metadata(self, response) -> List[Dict[str, str]]:
        """Extract grounding sources from Gemini response."""
        sources = []
        
        try:
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                
                # Check for grounding metadata
                if hasattr(candidate, 'grounding_metadata') and candidate.grounding_metadata:
                    grounding_meta = candidate.grounding_metadata
                    
                    # Extract from grounding chunks
                    if hasattr(grounding_meta, 'grounding_chunks'):
                        for chunk in grounding_meta.grounding_chunks:
                            if hasattr(chunk, 'web'):
                                sources.append({
                                    'title': getattr(chunk.web, 'title', 'Unknown'),
                                    'url': getattr(chunk.web, 'uri', ''),
                                    'snippet': getattr(chunk, 'snippet', '')
                                })
                                
        except Exception as e:
            logger.warning(f"Error extracting grounding metadata: {e}")
        
        logger.info(f"Extracted {len(sources)} grounding sources")
        return sources
    
    def _verify_sources(self, sources: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
        """
        Verify sources are from trusted legal domains.
        """
        verified = []
        flagged = []
        
        for source in sources:
            url = source.get('url', '')
            is_trusted = self._is_trusted_domain(url)
            
            source_copy = source.copy()
            source_copy['verified'] = is_trusted
            
            if is_trusted:
                verified.append(source_copy)
            else:
                source_copy['warning'] = 'Not from primary legal database'
                flagged.append(source_copy)
        
        return verified, flagged
    
    def _is_trusted_domain(self, url: str) -> bool:
        """Check if URL is from a trusted domain."""
        if not url:
            return False
        
        try:
            parsed = urlparse(url)
            domain = parsed.netloc.lower()
            
            for trusted in self.TRUSTED_DOMAINS:
                if trusted.startswith('.'):
                    # Suffix match (e.g., .gov.in)
                    if domain.endswith(trusted):
                        return True
                else:
                    # Exact or subdomain match
                    if domain == trusted or domain.endswith('.' + trusted):
                        return True
            
            return False
            
        except Exception:
            return False
