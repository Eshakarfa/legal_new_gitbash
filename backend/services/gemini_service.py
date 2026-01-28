import google.generativeai as genai
import logging
import time
from typing import Optional
from config import settings

logger = logging.getLogger(__name__)

class GeminiService:
    """
    Service for interacting with Google Gemini API for answer generation.
    """
    
    def __init__(self):
        self.api_key = settings.GEMINI_API_KEY
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        
        # Generation configuration
        self.generation_config = {
            "temperature": 0.3,
            "top_p": 0.95,
            "top_k": 40,
            "max_output_tokens": 1000,
        }
        
        # Safety settings (adjusted for legal content)
        self.safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                "threshold": "BLOCK_NONE"
            },
            {
                "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                "threshold": "BLOCK_NONE"
            }
        ]
        
        # Initialize model - Using gemini-2.5-flash-lite as specified
        try:
            # Try gemini-2.5-flash-lite (latest recommended model)
            self.model = genai.GenerativeModel(
                model_name="gemini-2.5-flash-lite",
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            self.model_name = "gemini-2.5-flash-lite"
            logger.info("GeminiService initialized with model: gemini-2.5-flash-lite")
        except Exception as e:
            logger.warning(f"Failed to initialize gemini-2.5-flash-lite, trying gemini-2.0-flash-exp: {e}")
            try:
                self.model = genai.GenerativeModel(
                    model_name="gemini-2.0-flash-exp",
                    generation_config=self.generation_config,
                    safety_settings=self.safety_settings
                )
                self.model_name = "gemini-2.0-flash-exp"
                logger.info("GeminiService initialized with model: gemini-2.0-flash-exp")
            except Exception as e2:
                logger.warning(f"Failed to initialize gemini-2.0-flash-exp, trying gemini-1.5-flash: {e2}")
                try:
                    self.model = genai.GenerativeModel(
                        model_name="gemini-1.5-flash",
                        generation_config=self.generation_config,
                        safety_settings=self.safety_settings
                    )
                    self.model_name = "gemini-1.5-flash"
                    logger.info("GeminiService initialized with model: gemini-1.5-flash")
                except Exception as e3:
                    logger.error(f"Failed to initialize Gemini model: {e3}")
                    raise
        
        # Rate limiting tracking - Increased interval to avoid 429 errors
        self.last_request_time = 0
        self.min_request_interval = 2.0  # 2 seconds between requests to avoid rate limits
    
    def generate_answer(self, prompt: str, temperature: Optional[float] = None, 
                       max_tokens: Optional[int] = None) -> str:
        """
        Send a prompt to Gemini and get a response.
        
        Args:
            prompt: Complete RAG prompt with context and question
            temperature: Optional override for temperature
            max_tokens: Optional override for max tokens
            
        Returns:
            Generated answer as string
            
        Raises:
            Exception: For various API errors
        """
        try:
            # Override config if needed
            if temperature is not None or max_tokens is not None:
                config = self.generation_config.copy()
                if temperature is not None:
                    config["temperature"] = temperature
                if max_tokens is not None:
                    config["max_output_tokens"] = max_tokens
                
                model = genai.GenerativeModel(
                    model_name=self.model_name,  # Use the same model that was initialized
                    generation_config=config,
                    safety_settings=self.safety_settings
                )
            else:
                model = self.model
            
            # Rate limiting: Ensure minimum interval between requests
            current_time = time.time()
            time_since_last_request = current_time - self.last_request_time
            if time_since_last_request < self.min_request_interval:
                sleep_time = self.min_request_interval - time_since_last_request
                logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
                time.sleep(sleep_time)
            
            # Retry logic with exponential backoff
            max_retries = 3
            retry_delay = 2  # Increased initial delay from 1 to 2 seconds
            
            for attempt in range(max_retries):
                try:
                    # Send request
                    self.last_request_time = time.time()
                    response = model.generate_content(prompt)
                    
                    # Extract answer
                    if not response or not response.text:
                        raise Exception("Empty response from Gemini API")
                    
                    answer = response.text.strip()
                    
                    logger.info(f"Generated answer: {len(answer)} characters")
                    return answer
                    
                except Exception as e:
                    error_str = str(e).lower()
                    
                    # Check for specific error types
                    if 'quota' in error_str or 'rate' in error_str or '429' in error_str:
                        if attempt < max_retries - 1:
                            # Exponential backoff with longer delays for rate limits
                            wait_time = retry_delay * (2 ** attempt)  # 2s, 4s, 8s
                            logger.warning(f"Rate limit/quota issue (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                            time.sleep(wait_time)
                            continue
                        else:
                            raise Exception("Gemini API rate limit exceeded. Please wait a moment and try again.")
                    
                    elif 'safety' in error_str or 'blocked' in error_str:
                        raise Exception("Response was filtered due to safety settings. Please rephrase your question.")
                    
                    elif 'overloaded' in error_str:
                        if attempt < max_retries - 1:
                            wait_time = retry_delay * (2 ** attempt)
                            logger.warning(f"Model overloaded (attempt {attempt + 1}/{max_retries}), retrying in {wait_time}s...")
                            time.sleep(wait_time)
                            continue
                        else:
                            raise Exception("Gemini API is overloaded. Please try again later.")
                    
                    else:
                        # Unknown error
                        if attempt < max_retries - 1:
                            logger.warning(f"API error, retrying ({attempt + 1}/{max_retries}): {e}")
                            time.sleep(retry_delay)
                            retry_delay *= 2
                            continue
                        else:
                            raise Exception(f"Error generating answer: {str(e)}")
            
            raise Exception("Failed to generate answer after multiple retries")
            
        except Exception as e:
            logger.error(f"Error in generate_answer: {e}")
            raise
