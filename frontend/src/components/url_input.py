import streamlit as st
import re

def is_valid_url(url: str) -> bool:
    """Validates if the given string is a valid URL."""
    # This regex is a simplified version for common web URLs
    regex = re.compile(
        r'^(https?://)'  # Must start with http:// or https://
        r'([a-z0-9-]+\.)+[a-z]{2,}'  # Domain name
        r'(:[0-9]+)?'  # Optional port
        r'(/.*)?$', re.IGNORECASE)  # Optional path
    return re.match(regex, url) is not None

def url_input_component():
    """
    Renders the URL input text box and returns the validated URL.
    Returns None if the URL is invalid or not provided.
    """
    url = st.text_input("Enter a URL to analyze:", placeholder="e.g., https://www.example.com")

    if not url:
        st.session_state.error_message = "Please enter a URL."
        return None
        
    if not is_valid_url(url):
        st.session_state.error_message = "Invalid URL format. Please enter a valid URL starting with http:// or https://."
        return None
    
    # Clear any previous error message if input is now valid
    if 'error_message' in st.session_state:
        del st.session_state.error_message
        
    return url
