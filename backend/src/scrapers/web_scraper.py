# backend/src/scrapers/web_scraper.py
import time
import logging
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.options import Options

class WebScraper:
    """
    A robust web scraper using Selenium to handle dynamic JavaScript-driven websites.
    """
    
    def __init__(self, timeout=30):
        self.timeout = timeout
        self.driver = self._initialize_driver()

    def _initialize_driver(self):
        """Initializes a headless Chrome WebDriver."""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--log-level=3")  # Suppress console logs
        
        try:
            service = ChromeService(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
            driver.set_page_load_timeout(self.timeout)
            logging.info("Selenium WebDriver initialized successfully.")
            return driver
        except Exception as e:
            logging.error(f"Failed to initialize Selenium WebDriver: {e}")
            raise

    def scrape(self, url: str) -> dict:
        """
        Fetches the full HTML content of a URL after JavaScript rendering
        and counts images and words.
        
        Args:
            url: The URL to scrape.
            
        Returns:
            A dictionary with 'content', 'image_count', and 'word_count' on success, 
            or 'error' on failure.
        """
        try:
            logging.info(f"Attempting to scrape URL with Selenium: {url}")
            
            self.driver.get(url)
            
            # Wait for dynamic content to load (adjust sleep time if necessary)
            time.sleep(5)
            
            html_content = self.driver.page_source
            content_length = len(html_content)

            if content_length < 100:
                error_message = f"Content length ({content_length} bytes) is too small."
                logging.error(f"Scraping failed for {url}: {error_message}")
                return {"error": error_message}

            logging.info(f"Fetched HTML content for {url}:\n{html_content}")
            
            soup = BeautifulSoup(html_content, 'html.parser')
            
            image_count = len(soup.find_all('img'))
            logging.info(f"Found {image_count} image tags on the page.")

            text_content = soup.get_text()
            word_count = len(text_content.split())
            logging.info(f"Found {word_count} words on the page.")

            logging.info(f"Successfully scraped {content_length} bytes from URL: {url}")
            return {"content": html_content, "image_count": image_count, "word_count": word_count}

        except Exception as e:
            error_message = f"An unexpected error occurred with Selenium: {e}"
            logging.critical(f"An unexpected error occurred for URL {url}: {error_message}")
            return {"error": error_message}
        finally:
            # It's good practice to quit the driver, but for a long-running
            # service, you might want to manage the driver's lifecycle differently.
            pass

    def close(self):
        """Closes the WebDriver session."""
        if self.driver:
            self.driver.quit()
            logging.info("Selenium WebDriver session closed.")
