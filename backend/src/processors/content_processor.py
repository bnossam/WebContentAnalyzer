# backend/processors/content_processor.py

class ContentProcessor:
    def process(self, content):
        # Simple content processing
        return " ".join(content.split())
