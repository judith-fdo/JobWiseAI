# Job search/recommendation API routes
from fastapi import APIRouter, Query, HTTPException, Depends
from typing import List, Optional
from app.models.job_model import Job, JobSearchParams, JobResponse
from app.services.rag_pipeline import get_job_recommendations
from app.database.mongodb import get_job_collection

# Create a router instance
router = APIRouter()

# GET endpoint to search for jobs with multiple parameters
@router.get("/search", response_model=JobResponse)
async def search_jobs(
    query: Optional[str] = Query(None, description="Search terms for job title or description"),
    location: Optional[str] = Query(None, description="Job location filter"),
    company: Optional[str] = Query(None, description="Company name filter"),
    limit: int = Query(10, ge=1, le=100, description="Number of results to return"),
    skip: int = Query(0, ge=0, description="Number of results to skip (for pagination)"),
):
    """
    Search for jobs based on different criteria.
    Returns paginated results with metadata.
    """
    # In a real implementation, we'd query MongoDB and use filters
    # For now, we'll return mock data
    mock_jobs = [
        Job(
            id="1",
            title="Python Developer",
            company="TechCorp",
            location="Remote",
            description="Develop backend services using Python, FastAPI, and MongoDB",
            url="https://example.com/job1",
        ),
        Job(
            id="2",
            title="Data Scientist",
            company="AI Solutions",
            location="New York, NY",
            description="Apply machine learning to solve business problems",
            url="https://example.com/job2",
        ),
        Job(
            id="3",
            title="Frontend Developer",
            company="WebWorks",
            location="San Francisco, CA",
            description="Build user interfaces using React.js",
            url="https://example.com/job3",
        )
    ]
    
    # Apply filtering based on query parameters
    filtered_jobs = mock_jobs
    if query:
        filtered_jobs = [job for job in filtered_jobs 
                        if query.lower() in job.title.lower() 
                        or query.lower() in job.description.lower()]
    if location:
        filtered_jobs = [job for job in filtered_jobs 
                        if location.lower() in job.location.lower()]
    if company:
        filtered_jobs = [job for job in filtered_jobs 
                        if company.lower() in job.company.lower()]
    
    # Apply pagination
    paginated_jobs = filtered_jobs[skip:skip + limit]
    
    # Return structured response
    return JobResponse(
        jobs=paginated_jobs,
        total=len(filtered_jobs),
        limit=limit,
        skip=skip
    )

# GET endpoint to get job recommendations based on user profile or job description
@router.get("/recommendations", response_model=List[Job])
async def get_recommendations(
    job_id: Optional[str] = Query(None, description="Get similar jobs to this one"),
    user_profile: Optional[str] = Query(None, description="User profile/skills to match"),
    limit: int = Query(5, ge=1, le=20, description="Number of recommendations"),
):
    """
    Get job recommendations based on a job ID or user profile.
    Uses RAG to find semantically similar jobs.
    """
    if not job_id and not user_profile:
        raise HTTPException(status_code=400, detail="Either job_id or user_profile is required")
        
    # Mock recommendations for now
    # In a real implementation, we would use our RAG pipeline
    mock_recommendations = [
        Job(
            id="4",
            title="Senior Python Engineer",
            company="SoftwareCo",
            location="Remote",
            description="Lead Python development for cloud services",
            url="https://example.com/job4",
        ),
        Job(
            id="5",
            title="Backend Developer",
            company="TechStart",
            location="Austin, TX",
            description="Build APIs and microservices using FastAPI",
            url="https://example.com/job5",
        )
    ]
    
    return mock_recommendations[:limit]

# GET endpoint to get details about a specific job
@router.get("/{job_id}", response_model=Job)
async def get_job(job_id: str):
    """Get detailed information about a specific job."""
    # In a real implementation, we'd query MongoDB by ID
    # For now, return mock data
    mock_job = Job(
        id=job_id,
        title="Python Developer",
        company="TechCorp",
        location="Remote",
        description="Develop backend services using Python, FastAPI, and MongoDB",
        url="https://example.com/job1",
    )
    
    return mock_job
