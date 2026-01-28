import requests
import re
import logging
import os
from typing import Optional, Dict
from bs4 import BeautifulSoup
from config import settings

logger = logging.getLogger(__name__)

class IndianKanoonService:
    """
    Service for interacting with Indian Kanoon API to fetch full judgment texts.
    """
    
    def __init__(self):
        self.api_token = settings.INDIANKANOON_API_TOKEN
        self.base_url = 'https://api.indiankanoon.org'
        self.headers = {
            'Authorization': f'Token {self.api_token}',
            'Accept': 'application/json'
        }
        logger.info(f"IndianKanoonService initialized with base URL: {self.base_url}")
    
    def extract_docid_from_url(self, indian_kanoon_url: str) -> str:
        """
        Extract document ID from Indian Kanoon URL.
        
        Args:
            indian_kanoon_url: URL like "https://indiankanoon.org/doc/91938676/"
            
        Returns:
            Document ID as string (e.g., "91938676")
            
        Raises:
            ValueError: If URL format is invalid
        """
        try:
            # Pattern: https://indiankanoon.org/doc/(\d+)/
            pattern = r'https?://(?:www\.)?indiankanoon\.org/doc/(\d+)/?'
            match = re.search(pattern, indian_kanoon_url)
            
            if not match:
                raise ValueError(f"Invalid Indian Kanoon URL format: {indian_kanoon_url}")
            
            docid = match.group(1)
            logger.info(f"Extracted docid: {docid} from URL: {indian_kanoon_url}")
            return docid
            
        except Exception as e:
            logger.error(f"Error extracting docid from URL: {e}")
            raise
    
    def fetch_full_judgment(self, docid: str) -> Dict:
        """
        Fetch full judgment data from Indian Kanoon API.
        
        Args:
            docid: Document ID (string or integer)
            
        Returns:
            Dictionary containing judgment data:
            {
                "docid": docid,
                "title": case title,
                "full_text": cleaned judgment text,
                "raw_doc": original HTML doc,
                "metadata": {...}
            }
            
        Raises:
            Various exceptions for API errors
        """
        try:
            # Construct API URL
            url = f'{self.base_url}/doc/{docid}/'
            logger.info(f"Fetching judgment from: {url}")
            
            # Retry logic with exponential backoff
            max_retries = 3
            retry_delay = 2  # seconds
            
            for attempt in range(max_retries):
                try:
                    response = requests.post(
                        url,
                        headers=self.headers,
                        timeout=30
                    )
                    
                    # Check for successful response
                    if response.status_code == 200:
                        break
                    elif response.status_code == 403:
                        raise Exception("Authentication failed. Please check API token.")
                    elif response.status_code == 404:
                        raise Exception(f"Document not found: {docid}")
                    elif response.status_code == 429:
                        logger.warning(f"Rate limit hit, retrying in {retry_delay}s...")
                        import time
                        time.sleep(retry_delay)
                        retry_delay *= 2
                        continue
                    else:
                        raise Exception(f"API error: {response.status_code}")
                        
                except requests.exceptions.Timeout:
                    if attempt < max_retries - 1:
                        logger.warning(f"Timeout, retrying ({attempt + 1}/{max_retries})...")
                        continue
                    else:
                        raise Exception("Request timeout after multiple retries")
                        
                except requests.exceptions.ConnectionError:
                    if attempt < max_retries - 1:
                        logger.warning(f"Connection error, retrying ({attempt + 1}/{max_retries})...")
                        continue
                    else:
                        raise Exception("Connection error after multiple retries")
            
            # Parse JSON response
            data = response.json()
            
            # Check for API error in response
            if 'errmsg' in data:
                raise Exception(f"API Error: {data['errmsg']}")
            
            # Validate response has required fields
            if 'doc' not in data or not data['doc']:
                raise Exception("Response missing 'doc' field or empty")
            
            # Check if doc has substantial content
            if len(data['doc']) < 500:
                logger.warning(f"Document seems too short: {len(data['doc'])} characters")
            
            # Clean the judgment text
            full_text = self.clean_judgment_text(data['doc'])
            
            # Construct result
            result = {
                "docid": docid,
                "title": data.get('title', 'Unknown Title'),
                "full_text": full_text,
                "raw_doc": data['doc'],
                "metadata": {
                    "docsource": data.get('docsource', ''),
                    "publishdate": data.get('publishdate', ''),
                    "courtcopy": data.get('courtcopy', False),
                    "cites": data.get('cites', [])[:10],
                    "citedby": data.get('citedby', [])[:10]
                }
            }
            
            logger.info(f"Successfully fetched judgment {docid}: {len(full_text)} characters")
            return result
            
        except Exception as e:
            logger.error(f"Error fetching judgment {docid}: {e}")
            raise
    
    def clean_judgment_text(self, raw_doc: str) -> str:
        """
        Clean the judgment text from HTML formatting.
        
        Args:
            raw_doc: Raw HTML document text
            
        Returns:
            Cleaned plain text
        """
        try:
            # Parse HTML with BeautifulSoup
            soup = BeautifulSoup(raw_doc, 'html.parser')
            
            # Extract text content with paragraph breaks preserved
            text = soup.get_text(separator='\n')
            
            # Clean the text while preserving paragraph structure
            # Replace multiple spaces with single space (but preserve newlines)
            text = re.sub(r'[ \t]+', ' ', text)
            
            # Replace multiple newlines with double newline (paragraph break)
            text = re.sub(r'\n\n+', '\n\n', text)
            
            # Remove page numbers, headers, footers (common patterns)
            text = re.sub(r'Page \d+ of \d+', '', text)
            text = re.sub(r'^\d+\s*$', '', text, flags=re.MULTILINE)
            
            # Strip leading/trailing whitespace from each line
            lines = [line.strip() for line in text.split('\n')]
            text = '\n'.join(lines)
            
            # Ensure proper paragraph spacing
            text = re.sub(r'\n\n+', '\n\n', text)
            
            # Strip leading/trailing whitespace
            text = text.strip()
            
            return text
            
        except Exception as e:
            logger.error(f"Error cleaning judgment text: {e}")
            # Return original if cleaning fails
            return raw_doc
    
    def is_judgment_cached(self, case_id: str, mongo_repo) -> bool:
        """
        Check if judgment is cached in MongoDB.
        
        Args:
            case_id: Case identifier
            mongo_repo: MongoDB repository instance
            
        Returns:
            True if cached and not expired, False otherwise
        """
        try:
            cached = mongo_repo.db['cached_judgments'].find_one({'case_id': case_id})
            
            if not cached:
                return False
            
            # Check expiration
            from datetime import datetime
            if 'expires_at' in cached:
                if cached['expires_at'] < datetime.utcnow():
                    logger.info(f"Cache expired for case {case_id}")
                    return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking cache: {e}")
            return False
    
    def get_cached_judgment(self, case_id: str, mongo_repo) -> Optional[Dict]:
        """
        Retrieve cached judgment from MongoDB.
        
        Args:
            case_id: Case identifier
            mongo_repo: MongoDB repository instance
            
        Returns:
            Cached judgment document or None
        """
        try:
            cached = mongo_repo.db['cached_judgments'].find_one({'case_id': case_id})
            return cached
            
        except Exception as e:
            logger.error(f"Error retrieving cached judgment: {e}")
            return None
