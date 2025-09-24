# Pydantic models for API
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Dict, Any

class Job(BaseModel):
    """
    Model representing a job posting.
    Used for both database representation and API responses.
    """
    id: str
    title: str
    description: str
    company: str
    location: str
    url: str
    # Optional fields with defaults
    salary_range: Optional[str] = None
    job_type: Optional[str] = None
    date_posted: Optional[str] = None
    skills: Optional[List[str]] = None
    # Vector embedding will be stored but not returned in API
    embedding: Optional[List[float]] = Field(None, exclude=True)

class JobSearchParams(BaseModel):
    """
    Model for job search parameters.
    Used for validating search requests.
    """
    query: Optional[str] = None
    location: Optional[str] = None
    company: Optional[str] = None
    job_type: Optional[str] = None
    min_salary: Optional[float] = None
    max_salary: Optional[float] = None
    skills: Optional[List[str]] = None
    date_posted_after: Optional[str] = None
    
class JobResponse(BaseModel):
    """
    Paginated response model for job searches.
    Includes metadata about the search results.
    """
    jobs: List[Job]
    total: int
    limit: int
    skip: int
    
class UserProfile(BaseModel):
    """
    Model representing a user's professional profile.
    Used for personalized job recommendations.
    """
    skills: List[str]
    experience: Optional[Dict[str, int]] = None  # e.g., {"Python": 3, "FastAPI": 1}
    job_titles: Optional[List[str]] = None
    preferred_locations: Optional[List[str]] = None
    preferred_job_types: Optional[List[str]] = None
    education: Optional[List[Dict[str, Any]]] = None
