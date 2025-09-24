# Simple chat routes for testing
from fastapi import APIRouter, HTTPException, Form, File, UploadFile
from fastapi.responses import JSONResponse
import uuid
from datetime import datetime

router = APIRouter()

# In-memory storage for testing
test_chats = {}

@router.get("/chat/list")
async def list_chats():
    """List all chat sessions"""
    try:
        chat_list = [
            {
                "chat_id": chat_id,
                "chat_name": chat_data["chat_name"],
                "cv_count": chat_data.get("cv_count", 0),
                "created_at": chat_data["created_at"],
                "updated_at": chat_data["updated_at"]
            }
            for chat_id, chat_data in test_chats.items()
        ]
        
        return {
            "success": True,
            "chat_sessions": chat_list
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing chats: {str(e)}")

@router.post("/chat/create")
async def create_chat(chat_name: str = Form("New Chat")):
    """Create a new chat session"""
    try:
        chat_id = str(uuid.uuid4())
        
        chat_data = {
            "chat_id": chat_id,
            "chat_name": chat_name,
            "cv_count": 0,
            "cvs": [],
            "created_at": datetime.utcnow().isoformat(),
            "updated_at": datetime.utcnow().isoformat()
        }
        
        test_chats[chat_id] = chat_data
        
        return {
            "success": True,
            "chat_id": chat_id,
            "chat_name": chat_name,
            "message": "Chat created successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating chat: {str(e)}")

@router.get("/chat/{chat_id}")
async def get_chat(chat_id: str):
    """Get a specific chat session"""
    try:
        if chat_id not in test_chats:
            raise HTTPException(status_code=404, detail="Chat not found")
            
        chat_data = test_chats[chat_id]
        
        return {
            "success": True,
            "chat_session": chat_data
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting chat: {str(e)}")

@router.post("/chat/{chat_id}/upload")
async def upload_cv_to_chat(
    chat_id: str,
    file: UploadFile = File(...)
):
    """Upload a CV file to a specific chat session"""
    try:
        if chat_id not in test_chats:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Validate file type
        allowed_types = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")
        
        # Generate CV ID and create CV data
        cv_id = str(uuid.uuid4())
        cv_data = {
            "cv_id": cv_id,
            "filename": file.filename,
            "uploaded_at": datetime.utcnow().isoformat(),
            "skills": {
                "technical_skills": ["Python", "FastAPI", "React", "JavaScript"],
                "soft_skills": ["Communication", "Problem Solving", "Team Work"],
                "languages": ["English", "Spanish"],
                "certifications": ["AWS Certified", "Google Cloud"]
            },
            "processing_status": "success"
        }
        
        # Add CV to the chat session
        chat_data = test_chats[chat_id]
        if "cvs" not in chat_data:
            chat_data["cvs"] = []
        
        chat_data["cvs"].append(cv_data)
        chat_data["cv_count"] = len(chat_data["cvs"])
        chat_data["updated_at"] = datetime.utcnow().isoformat()
        
        return {
            "success": True,
            "message": "CV uploaded and processed successfully",
            "cv_id": cv_id,
            "filename": file.filename,
            "skills": cv_data["skills"],
            "processing_status": "success"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error uploading CV: {str(e)}")

@router.delete("/chat/{chat_id}")
async def delete_chat(chat_id: str):
    """Delete a chat session"""
    try:
        if chat_id not in test_chats:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Remove the chat from memory
        del test_chats[chat_id]
        
        return {
            "success": True,
            "message": "Chat deleted successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error deleting chat: {str(e)}")

@router.put("/chat/{chat_id}/rename")
async def rename_chat(chat_id: str, new_name: str = Form(...)):
    """Rename a chat session"""
    try:
        if chat_id not in test_chats:
            raise HTTPException(status_code=404, detail="Chat not found")
        
        # Update the chat name
        test_chats[chat_id]["chat_name"] = new_name
        test_chats[chat_id]["updated_at"] = datetime.utcnow().isoformat()
        
        return {
            "success": True,
            "message": "Chat renamed successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error renaming chat: {str(e)}")