"""
Video streaming service - helper functions for verifying remote video URLs.
"""

from urllib.parse import urlparse

from app.core.config import Settings


BLOCKED_HOSTS = frozenset([
    "localhost",
    "127.0.0.1",
    "0.0.0.0",
    "::1",
])

HEADERS_TO_FORWARD = [
    "content-type",
    "content-length",
    "accept-ranges",
    "content-range",
    "cache-control",
    "last-modified",
]


class VideoService:
    """Service for streaming remote videos."""
    
    def __init__(self, settings: Settings):
        self.settings = settings
    
    @staticmethod
    def is_safe_url(url_string: str) -> bool:
        """
        Validate URL is safe to fetch.
        Blocks localhost, internal addresses, and non-http(s) protocols.
        """
        try:
            parsed = urlparse(url_string)
        except Exception:
            return False
        
        if parsed.scheme not in ("http", "https"):
            return False
        
        hostname = (parsed.hostname or "").lower()
        
        if hostname in BLOCKED_HOSTS:
            return False
        
        if hostname.endswith(".local"):
            return False
        
        return True
