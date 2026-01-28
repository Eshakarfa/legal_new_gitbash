"""
Research Chat Service for Legal Research Assistant

This service handles follow-up chat after research:
1. Answer questions using research context
2. Maintain conversation history
3. Provide citations for all claims
"""

import google.generativeai as genai
import logging
from typing import List, Dict, Optional, Any
from config import settings
from utils.gemini_rate_limiter import rate_limiter

logger = logging.getLogger(__name__)


class ResearchChatService:
    """
    Service for follow-up chat after research.
    Uses research context to answer questions with citations.
    Uses Gemini 2.5 Flash Lite via Google AI Studio.
    """
    
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        genai.configure(api_key=self.api_key)
        self.model_name = 'gemini-2.5-flash-lite'
        self.model = genai.GenerativeModel(self.model_name)
        
        logger.info(f"ResearchChatService initialized with {self.model_name}")
    
    async def answer_followup(
        self,
        question: str,
        research_context: Dict[str, Any],
        chat_history: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Answer follow-up questions using research context.
        """
        logger.info(f"Answering follow-up question: {question[:100]}...")
        
        # Build context from research session
        context = self._build_context(research_context)
        
        # Build chat history for prompt
        history_text = self._format_chat_history(chat_history)
        
        # Build prompt
        prompt = f"""
You are a legal research assistant helping with follow-up questions about completed research on Indian law.

## RESEARCH CONTEXT

### Original Query
{research_context.get('query', 'Not specified')}

### Research Report Summary
{self._truncate_text(research_context.get('report', {}).get('markdown', ''), 4000)}

### Available Case Law Sources
{context['cases_summary']}

### Web Research Findings
{context['web_summary']}

### File Analysis (if any)
{context['file_summary']}

---

## CONVERSATION HISTORY
{history_text}

---

## CURRENT QUESTION
User: {question}

---

## INSTRUCTIONS

1. Answer the question based on the research context provided above
2. **Cite your sources** - Reference case names, IndianKanoon links, or web sources for every claim
3. If the answer is in the research, quote or reference the relevant part
4. If the research doesn't contain the answer, say so and suggest what additional research might help
5. Be helpful but accurate - don't make up information
6. Use markdown formatting for clarity
7. Keep answers focused and relevant to the question

Format citations as:
- For cases: **[Case Name]** ([IndianKanoon Link](URL))
- For web sources: [Source Name](URL)
- For provisions: **Article X** or **Section Y of Act**

Provide your answer:
"""
        
        try:
            # Rate limit before generation
            await rate_limiter.acquire()
            
            response = self.model.generate_content(
                prompt,
                generation_config={
                    'temperature': 0.3,
                    'max_output_tokens': 2048
                }
            )
            
            answer = response.text if response.text else "I couldn't generate a response. Please try rephrasing your question."
            
            # Update chat history
            new_history = chat_history.copy()
            new_history.append({'role': 'user', 'content': question})
            new_history.append({'role': 'assistant', 'content': answer})
            
            logger.info(f"Generated follow-up answer: {len(answer)} characters")
            
            return {
                'answer': answer,
                'chat_history': new_history,
                'sources_referenced': self._extract_sources_from_answer(answer)
            }
            
        except Exception as e:
            logger.error(f"Error answering follow-up: {e}")
            
            error_answer = f"I encountered an error while processing your question: {str(e)}. Please try again."
            
            new_history = chat_history.copy()
            new_history.append({'role': 'user', 'content': question})
            new_history.append({'role': 'assistant', 'content': error_answer})
            
            return {
                'answer': error_answer,
                'chat_history': new_history,
                'error': str(e)
            }
    
    def _build_context(self, research_context: Dict) -> Dict[str, str]:
        """Build summarized context from research session."""
        context = {
            'cases_summary': '',
            'web_summary': '',
            'file_summary': ''
        }
        
        # Cases summary
        ik_results = research_context.get('ik_results', {})
        cases_found = ik_results.get('cases_found', {})
        if cases_found:
            cases_list = []
            for tid, case in list(cases_found.items())[:10]:
                cases_list.append(f"- **{case.get('title', 'Untitled')}** - {case.get('url', '')}")
            context['cases_summary'] = '\n'.join(cases_list)
        else:
            context['cases_summary'] = 'No case law sources available.'
        
        # Add case content summaries
        top_cases = ik_results.get('top_cases_content', [])
        if top_cases:
            content_summary = []
            for case in top_cases[:5]:
                if isinstance(case, dict) and case.get('content'):
                    content_summary.append(f"\n### {case.get('title', 'Case')}\n{self._truncate_text(case.get('content', ''), 500)}")
            if content_summary:
                context['cases_summary'] += '\n\n**Case Content Excerpts:**' + ''.join(content_summary)
        
        # Web summary
        web_results = research_context.get('web_results', {})
        if web_results.get('findings'):
            context['web_summary'] = self._truncate_text(web_results['findings'], 1500)
        else:
            context['web_summary'] = 'No web research findings available.'
        
        # File summary
        file_analysis = research_context.get('file_analysis')
        if file_analysis and not file_analysis.get('error'):
            context['file_summary'] = f"""
Document Type: {file_analysis.get('document_type', 'Unknown')}
Parties: {file_analysis.get('parties', {})}
Legal Issues: {', '.join(file_analysis.get('legal_issues', []))}
"""
        else:
            context['file_summary'] = 'No uploaded documents analyzed.'
        
        return context
    
    def _format_chat_history(self, chat_history: List[Dict]) -> str:
        """Format chat history for prompt."""
        if not chat_history:
            return "No previous conversation."
        
        formatted = []
        for msg in chat_history[-6:]:  # Last 6 messages (3 exchanges)
            role = msg.get('role', 'unknown')
            content = msg.get('content', '')
            if role == 'user':
                formatted.append(f"User: {content}")
            else:
                formatted.append(f"Assistant: {self._truncate_text(content, 500)}")
        
        return '\n\n'.join(formatted)
    
    def _truncate_text(self, text: str, max_length: int) -> str:
        """Truncate text to max length with ellipsis."""
        if len(text) <= max_length:
            return text
        return text[:max_length] + "..."
    
    def _extract_sources_from_answer(self, answer: str) -> List[str]:
        """Extract source references from the answer."""
        import re
        
        sources = []
        
        # Find markdown links
        links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', answer)
        for text, url in links:
            if 'indiankanoon' in url or '.gov.in' in url:
                sources.append({'text': text, 'url': url})
        
        return sources
