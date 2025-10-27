# backend/scrapers/content_extractor.py

from bs4 import BeautifulSoup

class ContentExtractor:
    def extract_main_content(self, soup: BeautifulSoup) -> str:
        """
        Extracts the main content from a BeautifulSoup object.
        This is a simple implementation and can be improved.
        """
        # A simple approach: find the main tag, or join all p tags.
        main_tag = soup.find('main')
        if main_tag:
            return main_tag.get_text(separator=' ', strip=True)
        
        # Fallback to joining all paragraphs
        paragraphs = soup.find_all('p')
        return ' '.join(p.get_text(separator=' ', strip=True) for p in paragraphs)

    def extract_title(self, soup: BeautifulSoup) -> str:
        """
        Extracts the title from a BeautifulSoup object.
        """
        return soup.title.string if soup.title else ''
