# backend/api/routes.py
from fastapi import APIRouter
from src.scrapers.web_scraper import WebScraper
from src.extractors.advanced_content_extractor import AdvancedContentExtractor
from src.services.gemini_analyzer import GeminiAnalyzer
from src.config.settings import GEMINI_API_KEY, GEMINI_MODEL
import logging
import asyncio

router = APIRouter()

async def analyze_single_url(url: str):
    """Analyzes a single URL. This function can be run concurrently."""
    scraper = WebScraper()
    try:
        extractor = AdvancedContentExtractor()
        
        logging.info(f"Starting analysis for URL: {url}")
        html_result = scraper.scrape(url)
        
        if "error" in html_result:
            logging.error(f"Scraping failed for {url}: {html_result['error']}")
            return {"url": url, "error": html_result['error']}

        html_content = html_result["content"]
        image_count = html_result.get("image_count", 0)
        word_count = html_result.get("word_count", 0)

        extracted_data = extractor.extract(html_content, url=url)
        extracted_data["media"]["image_count"] = image_count
        main_content = extracted_data["main_content"]
        
        logging.info(f"Content for {url} sent to LLM for analysis.")

        analyzer = GeminiAnalyzer(api_key=GEMINI_API_KEY, model_name=GEMINI_MODEL)
        # Run the synchronous analysis in a separate thread to avoid blocking the event loop
        ai_analysis = await asyncio.to_thread(analyzer.perform_full_analysis, main_content)
        
        logging.info(f"Successfully performed full AI analysis for {url} using Gemini.")

        return {
            "url": url,
            "word_count": word_count,
            "extracted_data": extracted_data,
            "ai_analysis": ai_analysis
        }
    except Exception as e:
        logging.error(f"An unexpected error occurred for {url}: {e}")
        return {"url": url, "error": f"An unexpected error occurred: {e}"}
    finally:
        scraper.close()

@router.post("/analyze")
async def analyze(urls: list[str]):
    """Analyzes a list of URLs concurrently."""
    tasks = [analyze_single_url(url) for url in urls]
    results = await asyncio.gather(*tasks)
    return results

