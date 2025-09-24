# Simple test chat routes
from fastapi import APIRouter

router = APIRouter()

@router.get("/list")
async def get_chat_sessions():
    """Simple test endpoint for chat sessions"""
    return {
        "success": True,
        "chat_sessions": [],
        "message": "Chat routes are working!"
    }

@router.post("/create")
async def create_chat_session():
    """Simple test endpoint for creating chat"""
    return {
        "success": True,
        "chat_id": "test-123",
        "message": "Test chat created!"
    }