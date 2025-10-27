# backend/main.py
import sys
import os
from fastapi import FastAPI
from src.api import routes

# Add the src directory to the Python path
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))
# Add the parent directory to the Python path to allow absolute imports
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


app = FastAPI()

app.include_router(routes.router)
