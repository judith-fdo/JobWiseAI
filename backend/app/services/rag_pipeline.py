# LangChain RAG pipeline
import os
from typing import List, Dict, Any, Optional
import numpy as np

# Import LangChain components
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
# Updated import for Groq
from langchain_groq import ChatGroq

# Import our own modules
from app.services.embedding import get_embedding_service
from app.database.faiss_index import get_index
from app.database.mongodb import find_job_by_id
from app.models.job_model import Job

# Constants
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")
DEFAULT_MODEL = "llama3-8b-8192"  # Groq's LLama 3 model

# Initialize LLM with Groq
def get_llm():
    """Get the LLM instance."""
    return ChatGroq(
        api_key=GROQ_API_KEY, 
        model_name=DEFAULT_MODEL,
        temperature=0.2,  # Lower temperature for more focused outputs
        max_tokens=1000,  # Limit token usage
    )

class JobRecommendationSystem:
    """
    RAG pipeline for job recommendations.
    
    This system:
    1. Takes a query (job description or user profile)
    2. Converts it to an embedding
    3. Searches for similar jobs in the vector index
    4. Retrieves the full job details from the database
    5. Optionally uses an LLM to enhance recommendations
    """
    
    def __init__(self):
        self.embedding_service = get_embedding_service()
        self.faiss_index = get_index()
        
    async def get_similar_jobs(self, query_text: str, k: int = 5) -> List[Dict]:
        """
        Get jobs similar to the query text.
        
        Args:
            query_text: Text to find similar jobs for
            k: Number of similar jobs to return
            
        Returns:
            List of job dictionaries
        """
        # Get the embedding for the query
        query_embedding = self.embedding_service.get_embedding(query_text)
        
        # Search for similar jobs
        similar_job_ids = self.faiss_index.search(query_embedding, k)
        
        # If no matches found, return empty list
        if not similar_job_ids:
            return []
        
        # Retrieve the full job details from MongoDB
        jobs = []
        for job_id, score in similar_job_ids:
            job_data = await find_job_by_id(job_id)
            if job_data:
                # Add the similarity score
                job_data["similarity_score"] = score
                jobs.append(job_data)
                
        return jobs
    
    async def get_job_recommendations(
        self, 
        job_id: Optional[str] = None,
        user_profile: Optional[str] = None,
        k: int = 5
    ) -> List[Dict]:
        """
        Get job recommendations based on a job ID or user profile.
        
        Args:
            job_id: ID of the job to get similar jobs for
            user_profile: User profile text to match against jobs
            k: Number of recommendations to return
            
        Returns:
            List of recommended job dictionaries
        """
        if job_id:
            # Get the job details
            job = await find_job_by_id(job_id)
            if not job:
                return []
                
            # Get similar jobs based on this job
            query_text = f"Job Title: {job['title']} Description: {job['description']}"
            return await self.get_similar_jobs(query_text, k)
            
        elif user_profile:
            # Get jobs similar to the user profile
            return await self.get_similar_jobs(user_profile, k)
            
        return []
        
    async def analyze_job_match(self, job_id: str, user_profile: str) -> Dict:
        """
        Analyze how well a job matches a user profile using RAG and LLM.
        
        Args:
            job_id: ID of the job to analyze
            user_profile: User profile text
            
        Returns:
            Dictionary with analysis results
        """
        # Get the job details
        job = await find_job_by_id(job_id)
        if not job:
            return {"error": "Job not found"}
            
        # Skip if no API key is set
        if not GROQ_API_KEY:
            return {
                "match_score": 0.7,  # Mock score
                "analysis": "LLM analysis not available (no API key)",
                "skills_match": [],
            }
        
        # Create a prompt for the LLM
        prompt = PromptTemplate.from_template(
            """
            You are an AI assistant that helps match job seekers with jobs.
            
            # Job Details:
            Title: {job_title}
            Company: {job_company}
            Description: {job_description}
            
            # User Profile:
            {user_profile}
            
            Analyze how well this job matches the user's profile. Consider skills, experience, and preferences.
            
            Respond with:
            1. A match score between 0 and 1 (where 1 is perfect match)
            2. A brief analysis of the match (2-3 sentences)
            3. A list of matching skills
            """
        )
        
        # Create the LLM chain
        llm = get_llm()
        chain = (
            {"job_title": lambda _: job["title"],
             "job_company": lambda _: job["company"],
             "job_description": lambda _: job["description"],
             "user_profile": lambda _: user_profile}
            | prompt
            | llm
            | StrOutputParser()
        )
        
        # Run the chain
        result = chain.invoke({})
        
        # Parse the result (in a real implementation, use a structured output parser)
        return {
            "match_score": 0.75,  # Mock score, would extract from LLM output
            "analysis": result,
            "job_id": job_id
        }

# Create a singleton instance
job_recommendation_system = JobRecommendationSystem()

async def get_job_recommendations(
    job_id: Optional[str] = None,
    user_profile: Optional[str] = None,
    k: int = 5
) -> List[Dict]:
    """Helper function to get job recommendations."""
    return await job_recommendation_system.get_job_recommendations(job_id, user_profile, k)
