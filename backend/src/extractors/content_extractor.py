# backend/src/extractors/content_extractor.py
import trafilatura
import logging

class ContentExtractor:
    """
    A class to intelligently extract main content and metadata from raw HTML.
    It uses the 'trafilatura' library to identify and isolate the primary
    article text, removing boilerplate like navigation, ads, and footers.
    """

    def extract(self, html_content: str, source_url: str):
        """
        Extracts the main content and available metadata from the given HTML.

        Args:
            html_content: The raw HTML of the page as a string.
            source_url: The original URL of the page, used by the extractor as a reference.

        Returns:
            A dictionary containing the extracted main content and a sub-dictionary
            of metadata (e.g., title, author, date), or None if extraction fails.
        """
        if not html_content:
            logging.warning("HTML content is empty. Cannot extract content.")
            return None

        logging.info(f"Starting content extraction for URL: {source_url}")
        
        # Use trafilatura to extract the main text content.
        # It's configured to exclude comments and tables to get cleaner text.
        main_content = trafilatura.extract(
            html_content,
            include_comments=False,
            include_tables=False,
            deduplicate=True,
            target_language='en'
        )

        if not main_content:
            logging.warning(f"Trafilatura could not extract main content from {source_url}.")
            return {
                "main_content": "",
                "metadata": {}
            }

        # Extract available metadata from the document.
        # Trafilatura can find elements like title, author, and publication date.
        metadata = trafilatura.extract_metadata(html_content)
        
        extracted_data = {
            "main_content": main_content,
            "metadata": {
                "title": metadata.title,
                "author": metadata.author,
                "date": metadata.date,
                "url": metadata.url or source_url, # Fallback to the source URL
            }
        }
        
        logging.info(f"Successfully extracted content and metadata from {source_url}.")
        return extracted_data
