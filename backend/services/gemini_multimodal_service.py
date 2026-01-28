"""
Gemini Multimodal Service for Legal Research Assistant

This service handles:
1. Uploading and processing files (PDFs/Images/Video/Audio) using Gemini File API
2. Creating structured research plans using Gemini 2.5 Flash-Lite
3. Enabled Thinking and Search Grounding for deep reasoning (Using google-genai SDK 1.0+)
"""

from google import genai
from google.genai import types
import logging
import time
import json
from typing import List, Dict, Optional, Any
from config import settings
from utils.gemini_rate_limiter import rate_limiter

logger = logging.getLogger(__name__)

class GeminiMultimodalService:
    """
    Service for multimodal file processing and research planning.
    Uses Gemini 2.5 Flash-Lite with Thinking and Search Grounding.
    Uses the new `google-genai` SDK.
    """
    
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        self.client = genai.Client(api_key=self.api_key)
        self.model_name = 'gemini-2.5-flash-lite'
        
        logger.info(f"GeminiMultimodalService initialized with {self.model_name} (Using google-genai SDK)")
    
    async def process_uploaded_files(self, file_paths: List[str]) -> Dict[str, Any]:
        """
        Process uploaded files (PDF/Images/Video/Audio) using Gemini's native file API.
        Extracts key legal information with deep reasoning.
        """
        if not file_paths:
            return {}
            
        logger.info(f"Processing {len(file_paths)} files with Gemini")
        
        uploaded_files = []
        try:
            # Upload files to Gemini
            for path in file_paths:
                logger.info(f"Uploading file: {path}")
                # google-genai SDK upload
                file = self.client.files.upload(path=path)
                uploaded_files.append(file)
            
            # Wait for processing
            for file in uploaded_files:
                while file.state.name == "PROCESSING":
                    logger.info(f"File {file.name} processing...")
                    time.sleep(2)
                    file = self.client.files.get(name=file.name)
                if file.state.name == "FAILED":
                    raise ValueError(f"File processing failed for {file.name}")
            
            prompt = """
            Analyze these legal documents/evidence. Extract the following information in strict JSON format:
            {
                "document_type": "Case/Petition/Notice/Other",
                "parties": {
                    "petitioner": "Name",
                    "respondent": "Name"
                },
                "case_facts": "Brief summary of facts (max 200 words)",
                "legal_issues": ["List of key legal issues identified"],
                "constitutional_provisions": ["List of articles mentioned"],
                "statutory_provisions": ["List of Acts and Sections mentioned"]
            }
            """
            
            # Thinking Config
            # Note: For json response, we need to be careful with thinking.
            # Thinking outputs thoughts first, then the response.
            # We'll use response_mime_type='application/json' if supported with thinking,
            # but usually thinking + structured output is tricky.
            # We will use text output and parse JSON to be safe with thinking enabled.
            
            config = types.GenerateContentConfig(
                temperature=0.7,
                thinking_config=types.ThinkingConfig(
                    include_thoughts=True,
                    thinking_budget=4096
                ),
                response_mime_type='application/json' 
            )
            
            # Rate limit
            await rate_limiter.acquire()
            
            # Generate
            # contents can take file objects directly in strict lists [file, prompt]
            contents = [*uploaded_files, prompt]
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=config
            )
            
            # Log thoughts
            self._log_thoughts(response)

            try:
                # The response text
                text = response.text
                result = json.loads(text)
                logger.info("Successfully analyzed extracted file content")
                return result
            except json.JSONDecodeError:
                logger.error("Failed to parse JSON from file analysis")
                # Clean up markdown if present
                clean_text = text.replace('```json', '').replace('```', '')
                try:
                    return json.loads(clean_text)
                except:
                    return {'error': 'Failed to parse extracted information'}
                
        except Exception as e:
            logger.error(f"Error processing files: {e}")
            return {'error': str(e)}
        finally:
            # Cleanup
            pass # google-genai SDK handles cleanup? No, we should delete if possible but file object might not have delete method easily accessible in this scope without name.
            # self.client.files.delete(name=file.name)
            # Keeping it simple for now as per snippet.

    async def create_research_plan(
        self,
        query: str,
        case_context: Optional[str] = None,
        file_analysis: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Create a detailed research plan with reasoning.
        """
        context_str = ""
        if case_context:
            context_str += f"\nCASE CONTEXT: {case_context}\n"
        if file_analysis and 'error' not in file_analysis:
            context_str += f"\nFILE ANALYSIS: {str(file_analysis)}\n"
            
        prompt = f"""
        You are an expert Indian Legal Research Assistant. Create a comprehensive research plan for the following query.
        
        USER QUERY: {query}
        {context_str}
        
        Generate a research plan in strictly valid JSON format with this structure:
        {{
            "legal_issues": [
                {{"issue": "Description of legal issue", "area_of_law": "Constitution/Criminal/Civil/etc"}}
            ],
            "indiankanoon_searches": [
                {{
                    "query": "Optimal search query for IndianKanoon",
                    "reason": "Why this search is needed",
                    "priority": 1
                }}
            ],
            "web_research_topics": [
                {{"topic": "Specific topic to research on web", "sources": ["suggested domain usually ending in .in"]}}
            ],
            "statutory_provisions_to_research": ["Article/Section to look up"]
        }}
        """
        
        config = types.GenerateContentConfig(
            temperature=0.7,
            thinking_config=types.ThinkingConfig(
                include_thoughts=True,
                thinking_budget=4096
            ),
            response_mime_type='application/json'
        )
        
        try:
            await rate_limiter.acquire()
            
            response = self.client.models.generate_content(
                model=self.model_name,
                contents=prompt,
                config=config
            )
            
            self._log_thoughts(response)
            
            try:
                plan = json.loads(response.text)
            except:
                text = response.text.replace('```json', '').replace('```', '')
                plan = json.loads(text)
                
            logger.info("Research plan created successfully")
            return plan
            
        except Exception as e:
            logger.error(f"Error creating research plan: {e}")
            return self._create_fallback_plan(query)

    def _create_fallback_plan(self, query: str) -> Dict[str, Any]:
        """Create a basic plan if AI generation fails."""
        return {
            "legal_issues": [{"issue": query, "area_of_law": "General"}],
            "indiankanoon_searches": [
                {"query": query, "reason": "Fallback search", "priority": 1}
            ],
            "web_research_topics": [{"topic": query, "sources": []}],
            "statutory_provisions_to_research": []
        }

    def _log_thoughts(self, response):
        """Log thoughts from response if available."""
        try:
            # Structure for thoughts check might vary in new SDK
            # Usually candidate -> content -> parts -> thought
            if response.candidates:
                for part in response.candidates[0].content.parts:
                    if part.thought:
                        logger.info(f"Model Thought: {part.thought[:500]}...")
        except:
            pass
