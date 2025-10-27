# backend/src/services/gemini_analyzer.py
import google.generativeai as genai
import logging
import json

class GeminiAnalyzer:
    def __init__(self, api_key: str, model_name: str):
        try:
            genai.configure(api_key=api_key)
            # Configure the model to expect a JSON response
            generation_config = genai.types.GenerationConfig(
                response_mime_type="application/json"
            )
            self.model = genai.GenerativeModel(
                model_name,
                generation_config=generation_config
            )
            logging.info(f"Gemini Analyzer Initialized successfully with model {model_name}.")
        except Exception as e:
            logging.error(f"Failed to initialize Gemini Analyzer: {e}")
            raise

    def perform_full_analysis(self, content: str):
        """
        Performs a comprehensive AI analysis on the given text, returning a structured JSON object.
        """
        logging.info("Performing full AI analysis with Gemini.")
        
        prompt = self._build_analysis_prompt(content)
        logging.info(f"LLM prompt content: {content}")
      
        
        try:
            response = self.model.generate_content(prompt)
            
            if not response.parts:
                logging.warning("Gemini response did not contain any parts.")
                return {"error": "AI analysis returned no data."}

            # The response should be a JSON string, parse it into a dictionary
            analysis_result = json.loads(response.text)
            logging.info("Successfully parsed AI analysis from Gemini.")
            return analysis_result

        except json.JSONDecodeError:
            logging.error("Failed to decode JSON from Gemini response.")
            return {"error": "AI service returned malformed data."}
        except Exception as e:
            logging.error(f"An error occurred during full AI analysis: {e}")
            return {"error": "An unexpected error occurred with the AI service."}

    def _build_analysis_prompt(self, content: str) -> str:
        """
        Constructs the detailed prompt for the comprehensive content analysis.
        """
        # Truncate content to a reasonable length to avoid excessive token usage
        truncated_content = content[:20000]

        return f"""
        Analyze the following web content and provide a comprehensive analysis.
        Return the output as a single, valid JSON object with the following structure and fields.
        Do not include any text or formatting outside of the JSON object.

        {{
          "summary": "A clear, simple summary of the website's purpose and content, written in plain language that a non-technical person can easily understand. Include 3-5 key bullet points highlighting the main takeaways. Avoid jargon and technical terms. Aim for around 150 words for the summary part.",
          "sentiment": {{
            "rating": "A single-word sentiment (e.g., Positive, Negative, Neutral, Mixed).",
            "reason": "A brief explanation for the sentiment rating."
          }},
          "topics": [
            "A list of 5-7 primary topics or themes discussed in the text."
          ],
          "readability": {{
            "rating": "A qualitative score (e.g., 'Easy to read', 'Moderately complex', 'Expert-level').",
            "reason": "A brief justification for the readability and accessibility score, mentioning sentence structure, vocabulary, and any potential accessibility issues."
          }},
          "seo_analysis": {{
            "suggested_title": "An SEO-friendly title for this content (under 60 characters).",
            "suggested_meta_description": "An SEO-friendly meta description (under 160 characters).",
            "identified_keywords": [
              "A list of 10-15 relevant SEO keywords, including long-tail variations."
            ]
          }},
          "competitive_insights": {{
            "target_audience": "A description of the likely target audience for this content.",
            "unique_angle": "What is the unique angle, perspective, or value proposition of this content compared to others on the same topic?"
          }},
          "classification": {{
            "primary_category": "The primary category of the website (e.g., E-commerce, Informational, SaaS, Social Media, Corporate).",
            "specific_page_type": "The specific type of the current page (e.g., Homepage, Product Detail Page, Blog Post, About Us, Contact Page).",
            "industry_and_niche": "The specific industry and niche the content belongs to (e.g., 'Technology - Cloud Computing', 'Fashion - Sustainable Streetwear').",
            "content_intent": "The likely intent of a user visiting this page (e.g., 'Transactional' to buy something, 'Informational' to learn, 'Navigational' to find another page, 'Commercial Investigation' to compare products).",
            "business_model": "The likely business model of the website (e.g., 'Direct Sales', 'Advertising', 'Subscription', 'Lead Generation')."
          }}
        }}

        Here is the content to analyze:
        ---
        {truncated_content}
        ---
        """
