# MongoDB connection
import os
from datetime import datetime
from typing import Dict, List, Optional
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase, AsyncIOMotorCollection
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Connection string - MongoDB Atlas (from .env file)
MONGO_URI = os.environ.get("MONGO_URI")
DB_NAME = os.environ.get("DB_NAME", "job_market_assistant")

if not MONGO_URI:
    raise ValueError("MONGO_URI not found in environment variables. Please check your .env file.")

# Sync client for scripts and utilities
client: MongoClient = None
db: Database = None

# Async client for FastAPI endpoints
async_client: AsyncIOMotorClient = None  
async_db: AsyncIOMotorDatabase = None

def init_db():
    """Initialize database connections."""
    global client, db, async_client, async_db
    
    # Initialize sync client
    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    
    # Initialize async client
    async_client = AsyncIOMotorClient(MONGO_URI)
    async_db = async_client[DB_NAME]
    
    print(f"Connected to MongoDB: {DB_NAME}")

def get_job_collection() -> Collection:
    """Get the jobs collection."""
    if db is None:
        init_db()
    return db.jobs

def get_cv_collection() -> Collection:
    """Get the CVs collection."""
    if db is None:
        init_db()
    return db.cvs

async def get_async_job_collection() -> AsyncIOMotorCollection:
    """Get the jobs collection (async)."""
    if async_db is None:
        init_db()
    return async_db.jobs

async def get_async_cv_collection() -> AsyncIOMotorCollection:
    """Get the CVs collection (async)."""
    if async_db is None:
        init_db()
    return async_db.cvs

# Initialize database on module import
init_db()

# Helper functions for common operations

async def find_jobs(filters: Dict, skip: int = 0, limit: int = 10) -> List[Dict]:
    """Find jobs matching the given filters with pagination."""
    collection = await get_async_job_collection()
    cursor = collection.find(filters).skip(skip).limit(limit)
    return await cursor.to_list(length=limit)

async def count_jobs(filters: Dict) -> int:
    """Count jobs matching the given filters."""
    collection = await get_async_job_collection()
    return await collection.count_documents(filters)

async def find_job_by_id(job_id: str) -> Optional[Dict]:
    """Find a job by its ID."""
    collection = await get_async_job_collection()
    return await collection.find_one({"id": job_id})

async def insert_job(job_data: Dict) -> str:
    """Insert a new job and return its ID."""
    collection = await get_async_job_collection()
    result = await collection.insert_one(job_data)
    return str(result.inserted_id)

# CV Processing Session functions

async def store_cv_session(session_data: Dict) -> str:
    """
    Store CV processing session data in MongoDB.
    This stores minimal metadata about processed CVs for tracking purposes.
    
    Args:
        session_data: Dictionary containing CV session information
    
    Returns:
        Inserted document ID
    """
    collection = await get_async_cv_collection()
    
    session_doc = {
        **session_data,
        'session_date': datetime.utcnow(),
        'session_type': 'cv_processing'
    }
    
    result = await collection.insert_one(session_doc)
    return str(result.inserted_id)
