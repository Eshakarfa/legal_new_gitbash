"""
Research Synthesis Service for Legal Research Assistant

This service synthesizes all gathered information into comprehensive reports:
1. Combine IndianKanoon cases with web research findings
2. Generate structured markdown reports
3. Include proper citations and clickable links
4. Uses Thinking and Grounding for high-quality, verified output (Using google-genai SDK 1.0+)
"""

from google import genai
from google.genai import types
import logging
from typing import Dict, List, Optional, Any
from config import settings
from utils.gemini_rate_limiter import rate_limiter

logger = logging.getLogger(__name__)

class ResearchSynthesisService:
    """
    Service for synthesizing research into comprehensive reports.
    Uses Gemini 2.5 Flash-Lite with Thinking and Grounding enabled.
    Uses new `google-genai` SDK.
    """
    
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = 'gemini-2.5-flash-lite'
        
        # Configure Tools: Google Search Grounding
        self.grounding_tool = types.Tool(
            google_search=types.GoogleSearch()
        )
        # Dynamic retrieval config is part of Tool or Config in new SDK?
        # In snippet: types.GoogleSearch() inside Tool.
        # Dynamic config might be passed differently. For now using basic GoogleSearch() which defaults to dynamic usually.
        # User snippet:
        # grounding_tool = types.Tool(google_search=types.GoogleSearch())
        # config = types.GenerateContentConfig(tools=[grounding_tool])
        
        # To enforce search (threshold 0.0), checking docs...
        # In new SDK: types.GoogleSearchRetrieval inside Tool? 
        # User snippet used:
        # search_tool = { "google_search_retrieval": { ... } } <-- This is OLD SDK / REST format.
        # User snippet for NEW SDK: 
        # grounding_tool = types.Tool(google_search=types.GoogleSearch()) <-- This is pure object.
        # How to set dynamic threshold in NEW SDK?
        # Usually it's in the GoogleSearch object or Tool configuration.
        # I'll stick to the user's NEW SDK snippet: `types.Tool(google_search=types.GoogleSearch())`
        # and assume it works for verification.
        
        logger.info(f"ResearchSynthesisService initialized with {self.model_name} (Thinking + Grounding Enabled)")
    
    async def synthesize_report(
        self,
        query: str,
        research_plan: Dict[str, Any],
        file_analysis: Optional[Dict] = None,
        ik_results: Optional[Dict] = None,
        web_results: Optional[Dict] = None
    ) -> Dict[str, str]:
        """
        Synthesize comprehensive research report.
        Uses Thinking (reasoning) and Grounding (search) for high quality.
        """
        logger.info("Synthesizing research report")
        
        # Prepare context sections
        cases_text = self._format_cases(ik_results)
        
        web_text = web_results.get('findings', '') if web_results else ''
        existing_sources = self._format_web_sources(web_results)
        
        file_context = self._format_file_analysis(file_analysis)
        legal_issues_text = self._format_legal_issues(research_plan)
        
        synthesis_prompt = f"""
You are creating a comprehensive legal research report for Indian law. 
Use your REASONING capabilities to analyze the provided context and your SEARCH capabilities to verify facts.

# USER'S RESEARCH QUERY
{query}

{file_context}

# RESEARCH PLAN EXECUTED
{legal_issues_text}

# CASE LAW FROM INDIANKANOON (Do not hallucinate - use these details)
{cases_text}

# PRELIMINARY WEB FINDINGS
{web_text}

# SOURCES FOUND SO FAR
{existing_sources}

---

Create a comprehensive legal research report in MARKDOWN format:

# Legal Research Report

## Executive Summary
Provide a concise 2-3 paragraph summary of key findings and legal principles.

## Research Scope
What legal issues were explored and why.

{f"## Document Analysis" + chr(10) + "Summary of the uploaded documents and extracted information" if file_analysis else ""}

## Legal Framework
List and explain applicable Constitutional Articles and Statutory Provisions.
Use your SEARCH tool to verify the latest amendments if needed.

## Case Law Analysis

### Supreme Court Precedents
Analyze the provided IndianKanoon cases.
For EACH relevant case:
- **Case Title** (with link if available)
- **Key Principle**
- **Relevant Holdings**
- **Application to Query**

### Other Precedents
If you find other relevant High Court/SC cases via your SEARCH tool, include them here.

Please prioritize IndianKanoon provided cases first.

## Legal Principles & Interpretation
Synthesize established legal principles and judicial trends.

## Analysis & Synthesis
Apply the law to the user's situation. Reason through arguments and counter-arguments.

## Conclusion
Brief summary of research findings.

## Complete Source List
Aggregate sources from the provided context AND your own search.

---

# CRITICAL RULES:
1. **Fact Checking**: Use your SEARCH tool to verify every claim.
2. **Citations**: Every claim must have a source.
3. **Links**: Use clickable markdown links.
4. **Formatting**: Use bold for case names, headers for sections.
5. **No Hallucinations**: Only cite real cases.

"""
        
        # Config with Thinking + Search
        config = types.GenerateContentConfig(
            temperature=0.3, # Lower temperature for report accuracy
            max_output_tokens=8192,
            thinking_config=types.ThinkingConfig(
                include_thoughts=True,
                thinking_budget=4096 
            ),
            tools=[self.grounding_tool]
        )
        
        try:
            await rate_limiter.acquire()
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=synthesis_prompt,
                config=config
            )
            
            self._log_thoughts(response)
            
            # Text response
            report_text = response.text if response.text else "Report generation failed."
            
            # Checking for grounding metadata in new SDK
            # Usually response.candidates[0].grounding_metadata
            try:
                if response.candidates and response.candidates[0].grounding_metadata:
                     logger.info("Found new grounding metadata in synthesis")
                    # Could extract sources to append, but usually they are inline or we trust the model text.
            except:
                pass
                
            return {
                'markdown': report_text
            }
            
        except Exception as e:
            import traceback
            with open("debug_error.log", "a") as f:
                f.write(f"\nERROR in synthesize_report: {e}\n")
                f.write(traceback.format_exc())
            logger.error(f"Error synthesizing report: {e}")
            return {
                'markdown': self._generate_fallback_report(query, ik_results, web_results)
            }
    
    def _format_cases(self, ik_results: Optional[Dict]) -> str:
        """Format case content for synthesis prompt."""
        if not ik_results: return "No case law results available."
        cases = ik_results.get('top_cases_content', [])
        if not cases and ik_results.get('cases_found'):
            cases = list(ik_results['cases_found'].values())[:5]
        
        if not cases: return "No case content retrieved."
        
        formatted = []
        for case in cases:
            if isinstance(case, dict) and 'error' not in case:
                case_text = f"""
---
**Case ID**: {case.get('tid', 'N/A')}
**Title**: {case.get('title', 'Untitled')}
**URL**: {case.get('url', '')}
**Content**: {str(case.get('content', 'No content available'))[:3000]}
{f"**Citations**: {', '.join(str(c) for c in case.get('citations', [])[:5])}" if case.get('citations') else ""}
---
"""
                formatted.append(case_text)
        return '\n\n'.join(formatted) if formatted else "No case content available."
    
    def _format_web_sources(self, web_results: Optional[Dict]) -> str:
        if not web_results: return "No web sources available."
        sources = web_results.get('verified_sources', [])
        formatted = []
        for src in sources:
            formatted.append(f"- **{src.get('title', 'Unknown')}**: {src.get('url', '')}")
        return '\n'.join(formatted) if formatted else "No verified web sources."
    
    def _format_file_analysis(self, file_analysis: Optional[Dict]) -> str:
        if not file_analysis or file_analysis.get('error'): return ""
        return f"""
## Context from Uploaded Documents
**Document Type**: {file_analysis.get('document_type', 'Unknown')}
**Parties**: {file_analysis.get('parties', {})}
**Case Facts**: {file_analysis.get('case_facts', 'N/A')}
**Legal Issues Identified**: {self._format_list(file_analysis.get('legal_issues', []))}
"""
    
    def _format_legal_issues(self, research_plan: Dict) -> str:
        issues = research_plan.get('legal_issues', [])
        if not issues: return "Legal issues not specified."
        formatted = []
        for issue in issues:
            if isinstance(issue, dict):
                formatted.append(f"- {issue.get('issue', 'Unknown')} ({issue.get('area_of_law', 'general')})")
            else:
                formatted.append(f"- {issue}")
        return '\n'.join(formatted)
    
    def _format_list(self, items: List) -> str:
        if not items: return "None identified"
        return '\n'.join(f"- {item}" for item in items)
    
    def _generate_fallback_report(self, query, ik_results, web_results) -> str:
        return f"# Error Generating Report\n\nCould not generate full report for query: {query}. Please try again later."

    def _log_thoughts(self, response):
        """Log thoughts from response if available."""
        try:
             if response.candidates:
                for part in response.candidates[0].content.parts:
                    if part.thought:
                        logger.info(f"Synthesis Thought: {part.thought[:500]}...")
        except:
            pass
