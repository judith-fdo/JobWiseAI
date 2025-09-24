# backend/app/main.py
# Entry point for our FastAPI application

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import jobs, cv

# Create FastAPI app instance
app = FastAPI(
    title="JobWiseAI",
    description="API for job search, recommendations, and CV analysis",
    version="0.1.0"
)

# Configure CORS (Cross-Origin Resource Sharing)
# This allows our frontend (React) to make requests to our API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Frontend URLs
    allow_credentials=True,
    allow_methods=["*"],  # Allow all HTTP methods
    allow_headers=["*"],  # Allow all headers
)

# Include routers from different modules
app.include_router(jobs.router, prefix="/api/jobs", tags=["jobs"])
# Include the legacy CV router for backward compatibility
app.include_router(cv.router, prefix="/api/cv", tags=["cv"])

# Include CV processing with fixed FAISS initialization
from app.routes import cv_processing  
app.include_router(cv_processing.router, prefix="/api/cv-process", tags=["cv_processing"])

# Include the simple chat test router for debugging
from app.routes import simple_chat_test
app.include_router(simple_chat_test.router, prefix="/api", tags=["simple_chat_test"])

# Root endpoint  
@app.get('/')
def root():
    return {
        'message': 'JobWiseAI - Intelligent Job Market Assistant API',
        'docs': '/docs',  # Link to auto-generated Swagger docs
    }
