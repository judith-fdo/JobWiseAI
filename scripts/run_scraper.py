# Run scraping independently
import sys
import os
import argparse
from pathlib import Path
import json
import time

# Add the backend directory to Python path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from app.services.scraper import IndeedScraper
from app.database.mongodb import get_job_collection
from app.services.embedding import get_embedding_service
from app.database.faiss_index import get_index

def scrape_jobs(query, location, max_pages=3, save_to_db=True):
    """
    Scrape jobs and optionally save them to the database.
    
    Args:
        query: Job search query
        location: Job location
        max_pages: Maximum number of pages to scrape
        save_to_db: Whether to save results to MongoDB
    
    Returns:
        List of scraped job dictionaries
    """
    print(f"Scraping jobs for query: '{query}' in location: '{location}'")
    
    # Initialize scraper
    scraper = IndeedScraper(headless=True)
    
    try:
        # Search for jobs
        jobs = scraper.search_jobs(query, location, max_pages)
        print(f"Found {len(jobs)} jobs")
        
        # Get detailed information for each job
        detailed_jobs = []
        for i, job in enumerate(jobs):
            print(f"Getting details for job {i+1}/{len(jobs)}: {job['title']}")
            detailed_job = scraper.get_job_details(job["url"])
            detailed_jobs.append(detailed_job)
            
            # Add delay to avoid rate limiting
            time.sleep(1)
        
        # Save to database if requested
        if save_to_db and detailed_jobs:
            # Connect to MongoDB
            job_collection = get_job_collection()
            
            # Initialize embedding service
            embedding_service = get_embedding_service()
            
            # Initialize FAISS index
            faiss_index = get_index()
            
            # Create embeddings and save to database
            job_ids = []
            embeddings = []
            
            for job in detailed_jobs:
                # Generate embedding
                job_embedding = embedding_service.get_job_embedding(job)
                
                # Add embedding to job document
                job["embedding"] = job_embedding.tolist()
                
                # Insert into MongoDB
                try:
                    job_collection.insert_one(job)
                    print(f"Saved job to database: {job['title']}")
                    
                    # Keep track for FAISS index
                    job_ids.append(job["id"])
                    embeddings.append(job_embedding)
                except Exception as e:
                    print(f"Error saving job to database: {e}")
            
            # Add embeddings to FAISS index
            if job_ids:
                faiss_index.add_vectors(job_ids, embeddings)
                faiss_index.save_index()
                print(f"Added {len(job_ids)} job embeddings to FAISS index")
        
        return detailed_jobs
        
    finally:
        # Always close the browser
        scraper.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Scrape job postings from Indeed")
    parser.add_argument("query", help="Job search query")
    parser.add_argument("--location", default="", help="Job location (default: all locations)")
    parser.add_argument("--pages", type=int, default=3, help="Maximum number of pages to scrape")
    parser.add_argument("--no-db", action="store_true", help="Don't save results to database")
    
    args = parser.parse_args()
    
    # Scrape jobs
    jobs = scrape_jobs(args.query, args.location, args.pages, not args.no_db)
    
    # Print summary
    print(f"Successfully scraped {len(jobs)} jobs")
