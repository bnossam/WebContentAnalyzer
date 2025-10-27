import requests
import logging

class ApiClient:
    def __init__(self, base_url="http://localhost:8000/api"):
        self.base_url = base_url
        self.analyze_endpoint = f"{self.base_url}/analyze"
        logging.info(f"API Client initialized for base URL: {self.base_url}")

    def analyze_urls(self, urls: list[str]):
        """
        Calls the backend API to analyze the given list of URLs.
        Returns the JSON response from the API.
        """
        logging.info(f"Sending {len(urls)} URL(s) to backend for analysis.")
        try:
            response = requests.post(self.analyze_endpoint, json=urls)
            response.raise_for_status()  # Raises an HTTPError for bad responses (4xx or 5xx)
            logging.info("Successfully received analysis from backend.")
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"Could not connect to the analysis service: {e}")
            # Return an error structure that matches what the frontend expects for each URL
            return [{"url": url, "error": f"Could not connect to the analysis service: {e}"} for url in urls]
