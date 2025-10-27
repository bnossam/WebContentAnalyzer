# backend/src/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api import routes
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)

app = FastAPI(
    title="Web Content Analyzer API",
    description="An API to scrape, extract, and analyze web content.",
    version="1.0.0"
)

# CORS (Cross-Origin Resource Sharing)
# This allows the frontend (running on a different port) to communicate with the backend.
origins = [
    "http://localhost",
    "http://localhost:8501",  # Default Streamlit port
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the API routes
app.include_router(routes.router, prefix="/api")

@app.get("/", tags=["Root"])
def read_root():
    return {"message": "Welcome to the Web Content Analyzer API!"}
