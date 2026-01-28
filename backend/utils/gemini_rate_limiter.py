"""
Global Rate Limiter for Gemini API
Enforces rate limits across all services sharing the same API key.
"""

import time
import asyncio
import logging
from threading import Lock

logger = logging.getLogger(__name__)

class GeminiRateLimiter:
    """
    Singleton rate limiter for Gemini API.
    Enforces a strict global rate limit.
    """
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(GeminiRateLimiter, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
            
        self._initialized = True
        
        # Free Tier Limits for Gemini 2.5 Flash-Lite: 10 RPM (from user image)
        # 10 requests per minute = 1 request every 6 seconds
        # We add a small buffer (6.5s interval) to be safe
        self.requests_per_minute = 10
        self.min_interval = 6.5
        
        self.last_request_time = 0
        self.request_lock = asyncio.Lock()
        
        logger.info(f"GeminiRateLimiter initialized with {self.requests_per_minute} RPM (Interval: {self.min_interval}s)")

    async def acquire(self):
        """
        Acquire permission to make a request.
        Waits if necessary to enforce rate limit.
        """
        async with self.request_lock:
            current_time = time.time()
            time_since_last = current_time - self.last_request_time
            
            if time_since_last < self.min_interval:
                wait_time = self.min_interval - time_since_last
                logger.info(f"Rate limit enforcement: Waiting {wait_time:.2f}s before next Gemini request...")
                await asyncio.sleep(wait_time)
            
            self.last_request_time = time.time()

# Global instance
rate_limiter = GeminiRateLimiter()
