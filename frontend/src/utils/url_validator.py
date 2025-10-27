# frontend/src/utils/url_validator.py
import re
from urllib.parse import urlparse

def is_valid_url(url: str) -> bool:
    """
    Validates if the given string is a well-formed URL.
    It checks for a valid scheme (http or https) and a network location.
    """
    if not url:
        return False
    try:
        result = urlparse(url)
        # Scheme must be http or https and netloc (domain) must be present
        return all([result.scheme in ['http', 'https'], result.netloc])
    except ValueError:
        return False

def sanitize_url(url: str) -> str:
    """
    Sanitizes the URL by stripping leading/trailing whitespace.
    """
    return url.strip()

def get_url_validation_error(url: str) -> str | None:
    """
    Checks a URL and returns a specific error message if it's invalid.
    """
    sanitized_url = sanitize_url(url)
    if not sanitized_url:
        return "URL cannot be empty."
    
    try:
        result = urlparse(sanitized_url)
        if not result.scheme:
            return "Invalid URL: Missing scheme (e.g., 'http://' or 'https://')."
        if result.scheme not in ['http', 'https']:
            return f"Invalid URL: Scheme must be 'http' or 'https', not '{result.scheme}'."
        if not result.netloc:
            return "Invalid URL: Missing domain name (e.g., 'example.com')."
    except ValueError:
        return "Invalid URL: Could not parse the URL."
        
    return None
