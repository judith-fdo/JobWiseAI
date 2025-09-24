# Web scraping logic
import requests
from typing import List, Dict, Any, Optional
from bs4 import BeautifulSoup
import time
import random
import uuid
import json
from pathlib import Path
from datetime import datetime

# Selenium imports for dynamic content
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException

# Directory to save raw job data
RAW_DATA_DIR = Path("../data/raw")

class JobScraper:
    """
    Base class for job scrapers.
    
    This provides common functionality that specific site scrapers can inherit from.
    """
    
    def __init__(self, headless: bool = True):
        """
        Initialize the scraper.
        
        Args:
            headless: Whether to run the browser in headless mode
        """
        self.headless = headless
        self.driver = None
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36",
            "Accept-Language": "en-US,en;q=0.9",
        }
        
        # Ensure raw data directory exists
        RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        
    def _init_selenium(self):
        """Initialize Selenium WebDriver for sites that need JavaScript."""
        if self.driver is not None:
            return
            
        options = Options()
        if self.headless:
            options.add_argument("--headless")
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        
        # Initialize the Chrome driver
        self.driver = webdriver.Chrome(options=options)
        
    def close(self):
        """Close the browser if it's open."""
        if self.driver:
            self.driver.quit()
            self.driver = None
            
    def _make_request(self, url: str) -> Optional[str]:
        """
        Make an HTTP request and return the HTML content.
        
        Args:
            url: URL to request
            
        Returns:
            HTML content as string or None if failed
        """
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            return response.text
        except Exception as e:
            print(f"Error requesting {url}: {e}")
            return None
            
    def _save_job_data(self, jobs: List[Dict[str, Any]], source: str):
        """
        Save job data to disk.
        
        Args:
            jobs: List of job dictionaries
            source: Source of the jobs (e.g., 'indeed', 'linkedin')
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = RAW_DATA_DIR / f"{source}_jobs_{timestamp}.json"
        
        # Add source and timestamp to each job
        for job in jobs:
            job["source"] = source
            job["scraped_at"] = datetime.now().isoformat()
            
            # Generate a unique ID if none exists
            if "id" not in job:
                job["id"] = str(uuid.uuid4())
        
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
            
        print(f"Saved {len(jobs)} jobs to {filename}")
        return filename
        
class IndeedScraper(JobScraper):
    """Scraper for Indeed job listings."""
    
    def search_jobs(self, query: str, location: str = "", max_pages: int = 3) -> List[Dict[str, Any]]:
        """
        Search for jobs on Indeed.
        
        Args:
            query: Job search query
            location: Job location
            max_pages: Maximum number of pages to scrape
            
        Returns:
            List of job dictionaries
        """
        jobs = []
        
        # Format the search URL
        base_url = "https://www.indeed.com/jobs"
        params = {"q": query}
        if location:
            params["l"] = location
            
        # Initialize selenium for dynamic content
        self._init_selenium()
        
        for page in range(max_pages):
            # Add page parameter for pagination
            if page > 0:
                params["start"] = page * 10
                
            # Build the URL
            url_params = "&".join(f"{k}={v}" for k, v in params.items())
            url = f"{base_url}?{url_params}"
            
            # Load the page with Selenium
            try:
                self.driver.get(url)
                
                # Wait for job cards to load
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "div.job_seen_beacon"))
                )
                
                # Parse job cards
                soup = BeautifulSoup(self.driver.page_source, "html.parser")
                job_cards = soup.select("div.job_seen_beacon")
                
                if not job_cards:
                    print(f"No jobs found on page {page + 1}")
                    break
                    
                # Extract job data
                for card in job_cards:
                    try:
                        # Extract job title
                        title_elem = card.select_one("h2.jobTitle span")
                        title = title_elem.text.strip() if title_elem else "Unknown Title"
                        
                        # Extract company name
                        company_elem = card.select_one("span.companyName")
                        company = company_elem.text.strip() if company_elem else "Unknown Company"
                        
                        # Extract location
                        location_elem = card.select_one("div.companyLocation")
                        location = location_elem.text.strip() if location_elem else "Unknown Location"
                        
                        # Extract job link
                        job_id = card.get("data-jk", "")
                        job_url = f"https://www.indeed.com/viewjob?jk={job_id}" if job_id else ""
                        
                        # Extract snippet as description preview
                        description_elem = card.select_one("div.job-snippet")
                        description = description_elem.text.strip() if description_elem else ""
                        
                        # Add job to results
                        jobs.append({
                            "id": f"indeed_{job_id}" if job_id else str(uuid.uuid4()),
                            "title": title,
                            "company": company,
                            "location": location,
                            "description": description,
                            "url": job_url,
                        })
                    except Exception as e:
                        print(f"Error parsing job card: {e}")
                
                # Add delay to avoid rate limiting
                time.sleep(random.uniform(1, 3))
                
            except Exception as e:
                print(f"Error on page {page + 1}: {e}")
                break
                
        # Save the scraped data
        if jobs:
            self._save_job_data(jobs, "indeed")
            
        return jobs
        
    def get_job_details(self, job_url: str) -> Dict[str, Any]:
        """
        Get detailed information about a job from its URL.
        
        Args:
            job_url: URL of the job posting
            
        Returns:
            Job dictionary with detailed information
        """
        if not self.driver:
            self._init_selenium()
            
        job_data = {
            "url": job_url,
            "description": "",
        }
        
        try:
            # Load the job page
            self.driver.get(job_url)
            
            # Wait for job description to load
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "jobDescriptionText"))
            )
            
            # Parse job details
            soup = BeautifulSoup(self.driver.page_source, "html.parser")
            
            # Extract job title
            title_elem = soup.select_one("h1.jobsearch-JobInfoHeader-title")
            if title_elem:
                job_data["title"] = title_elem.text.strip()
                
            # Extract company
            company_elem = soup.select_one("div.jobsearch-CompanyInfoContainer a")
            if company_elem:
                job_data["company"] = company_elem.text.strip()
                
            # Extract location
            location_elem = soup.select_one("div.jobsearch-JobInfoHeader-subtitle div.jobsearch-JobInfoHeader-subItems")
            if location_elem:
                job_data["location"] = location_elem.text.strip()
                
            # Extract full description
            description_elem = soup.select_one("#jobDescriptionText")
            if description_elem:
                job_data["description"] = description_elem.text.strip()
                
            # Extract salary if available
            salary_elem = soup.select_one("span.jobsearch-JobMetadataHeader-item")
            if salary_elem and "$" in salary_elem.text:
                job_data["salary_range"] = salary_elem.text.strip()
                
            # Generate ID if not already set
            if "id" not in job_data:
                job_id = job_url.split("jk=")[-1] if "jk=" in job_url else ""
                job_data["id"] = f"indeed_{job_id}" if job_id else str(uuid.uuid4())
                
            return job_data
            
        except Exception as e:
            print(f"Error getting job details: {e}")
            return job_data

# Example usage
if __name__ == "__main__":
    scraper = IndeedScraper(headless=True)
    try:
        # Search for jobs
        jobs = scraper.search_jobs("python developer", "remote", max_pages=2)
        
        # Get detailed information for the first job
        if jobs:
            detailed_job = scraper.get_job_details(jobs[0]["url"])
            print(f"Detailed job: {detailed_job}")
    finally:
        # Always close the browser
        scraper.close()
