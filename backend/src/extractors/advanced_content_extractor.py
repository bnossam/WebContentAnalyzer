# backend/src/extractors/advanced_content_extractor.py
from bs4 import BeautifulSoup
import extruct
import logging
from newspaper import Article, ArticleException

class AdvancedContentExtractor:
    """
    A more sophisticated content extractor that combines multiple techniques
    to get the best possible content and metadata from a webpage.
    It uses a custom cleaning approach with BeautifulSoup and falls back
    to other libraries if needed.
    """

    # Common patterns for noise elements that can be safely removed
    NOISE_SELECTORS = [
        "nav", "header", "footer", "aside", ".advertisement", ".sidebar", 
        "#comments", "[class*='cookie']", "[class*='banner']", "[class*='modal']",
        "script", "style"
    ]

    def extract(self, html_content: str, url: str) -> dict:
        """
        Extracts structured data, metadata, and main content from HTML.
        """
        if not html_content:
            logging.warning("HTML content is empty. Cannot extract content.")
            return self._build_empty_result()

        logging.info(f"Starting advanced content extraction for URL: {url}")
        
        soup = BeautifulSoup(html_content, 'html.parser')

        # 1. Custom Noise Removal
        self._remove_noise(soup)

        # 2. Extract main content from the cleaned soup
        main_content = self._extract_main_text(soup)

        # 3. Extract metadata using newspaper3k for robustness
        metadata = self._extract_metadata(html_content, url)

        # 4. Extract structured data (JSON-LD, Microdata)
        structured_data = self._extract_structured_data(html_content, url)

        # 5. Extract media (images and videos)
        media = self._extract_media(soup)

        return {
            "main_content": main_content,
            "metadata": metadata,
            "structured_data": structured_data,
            "media": media
        }

    def _remove_noise(self, soup: BeautifulSoup):
        """
        Removes common noise elements from the BeautifulSoup object in place.
        """
        for selector in self.NOISE_SELECTORS:
            for element in soup.select(selector):
                element.decompose()
        logging.info("Removed noise elements based on predefined selectors.")

    def _extract_main_text(self, soup: BeautifulSoup) -> str:
        """
        Extracts the main text content from the cleaned BeautifulSoup object.
        It prioritizes <article> and <main> tags but falls back to the body.
        """
        article = soup.find("article")
        if article:
            logging.info("Found <article> tag, extracting text from it.")
            return self._clean_text(article.get_text(separator="\n", strip=True))

        main_tag = soup.find("main")
        if main_tag:
            logging.info("Found <main> tag, extracting text from it.")
            return self._clean_text(main_tag.get_text(separator="\n", strip=True))

        logging.info("No <article> or <main> tag found, falling back to body.")
        body = soup.find("body")
        if body:
            return self._clean_text(body.get_text(separator="\n", strip=True))
        
        return ""

    def _clean_text(self, text: str) -> str:
        """
        Cleans and normalizes text by removing excessive whitespace and newlines.
        """
        # Replace multiple newlines with a single one
        text = "\n".join([line.strip() for line in text.splitlines() if line.strip()])
        return text

    def _extract_metadata(self, html_content: str, url: str) -> dict:
        """
        Uses newspaper3k to extract rich metadata from the page.
        """
        try:
            article = Article(url)
            article.download(input_html=html_content)
            article.parse()
            
            return {
                "title": article.title,
                "authors": article.authors,
                "publish_date": article.publish_date.isoformat() if article.publish_date else None,
            }
        except (ArticleException, TypeError) as e:
            logging.error(f"Newspaper3k failed to extract metadata for {url}: {e}")
            return {"title": "", "authors": [], "publish_date": None}

    def _extract_structured_data(self, html_content: str, url: str) -> dict:
        """
        Extracts JSON-LD and Microdata from the page.
        """
        try:
            return extruct.extract(html_content, base_url=url, syntaxes=['json-ld', 'microdata'])
        except Exception as e:
            logging.error(f"Failed to extract structured data for {url}: {e}")
            return {}

    def _extract_media(self, soup: BeautifulSoup) -> dict:
        """
        Extracts image and video URLs from the page.
        """
        images = [img['src'] for img in soup.find_all('img') if 'src' in img.attrs]
        videos = [vid['src'] for vid in soup.find_all('video') if 'src' in vid.attrs]
        
        return {
            "image_count": len(images),
            "top_image": images[0] if images else None,
            "videos": videos
        }

    def _build_empty_result(self):
        return {
            "main_content": "",
            "metadata": {"title": "", "authors": [], "publish_date": None},
            "structured_data": {},
            "media": {"image_count": 0, "top_image": None, "videos": []}
        }
