# Simplified chat routes without async MongoDB calls
from fastapi import APIRouter, File, UploadFile, Form, HTTPException
from fastapi.responses import JSONResponse
from typing import Optional

from app.services.cv_processing_service import CVProcessingService
from app.services.cv_embeddings_service import CVEmbeddingsService
from app.services.simple_chat_manager import simple_chat_manager

router = APIRouter()

# Initialize services
cv_processor = CVProcessingService()
embeddings_service = CVEmbeddingsService()

@router.post("/create")
async def create_chat_session(
    chat_name: str = Form("New Chat"),
    user_id: Optional[str] = Form(None)
):
    """Create a new chat session."""
    try:
        chat_id = simple_chat_manager.create_chat_session(
            user_id=user_id,
            chat_name=chat_name
        )
        
        return {
            "success": True,
            "chat_id": chat_id,
            "chat_name": chat_name,
            "message": "Chat session created successfully"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to create chat session: {str(e)}")

@router.get("/list")
async def get_chat_sessions(user_id: Optional[str] = None):
    """Get all chat sessions."""
    try:
        sessions = simple_chat_manager.get_user_chat_sessions(user_id)
        
        return {
            "success": True,
            "chat_sessions": [
                {
                    "chat_id": session["chat_id"],
                    "chat_name": session["chat_name"],
                    "cv_count": session.get("cv_count", 0),
                    "created_at": session["created_at"].isoformat(),
                    "updated_at": session["updated_at"].isoformat()
                }
                for session in sessions
            ]
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat sessions: {str(e)}")

@router.get("/{chat_id}")
async def get_chat_session(chat_id: str):
    """Get a specific chat session."""
    try:
        session = simple_chat_manager.get_chat_session(chat_id)
        
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        return {
            "success": True,
            "chat_session": {
                "chat_id": session["chat_id"],
                "chat_name": session["chat_name"],
                "cv_count": session.get("cv_count", 0),
                "cvs": session.get("cvs", []),
                "created_at": session["created_at"].isoformat(),
                "updated_at": session["updated_at"].isoformat()
            }
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get chat session: {str(e)}")

@router.post("/{chat_id}/upload")
async def upload_cv_to_chat(
    chat_id: str,
    file: UploadFile = File(...),
    user_id: Optional[str] = Form(None)
):
    """Upload and process a CV within a chat session."""
    try:
        # Verify chat session exists
        session = simple_chat_manager.get_chat_session(chat_id)
        if not session:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        # Validate file type
        allowed_types = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
        if file.content_type not in allowed_types:
            raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")
        
        # Read file content
        file_content = await file.read()
        
        # Process CV
        result = cv_processor.process_cv(file_content, file.filename, user_id)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        # Store embeddings in FAISS (chat-specific)
        embeddings = result.get("embeddings")
        if embeddings is not None:
            chat_specific_cv_id = f"{chat_id}_{result['cv_id']}"
            
            embeddings_service.add_cv_embedding(
                cv_id=chat_specific_cv_id,
                embeddings=embeddings,
                metadata={**result, "chat_id": chat_id}
            )
            result["stored_in_faiss"] = True
            
            # Find similar CVs within the same chat
            similar_cvs = embeddings_service.search_similar_cvs(embeddings, k=5)
            result["similar_cvs"] = [
                {
                    "cv_id": cv_id.replace(f"{chat_id}_", ""),
                    "similarity_score": float(score),
                    "skills": metadata.get("skills", {}),
                    "filename": metadata.get("filename", "unknown")
                }
                for cv_id, score, metadata in similar_cvs
                if cv_id.startswith(f"{chat_id}_") and cv_id != chat_specific_cv_id
            ]
        else:
            result["stored_in_faiss"] = False
            result["similar_cvs"] = []
        
        # Add CV to chat session
        simple_chat_manager.add_cv_to_chat(chat_id, result)
        
        # Add chat context to result
        result["chat_id"] = chat_id
        result["chat_name"] = session["chat_name"]
        
        return result
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process CV: {str(e)}")

@router.put("/{chat_id}/rename")
async def rename_chat_session(
    chat_id: str,
    new_name: str = Form(...)
):
    """Rename a chat session."""
    try:
        success = simple_chat_manager.rename_chat_session(chat_id, new_name)
        
        if not success:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        return {
            "success": True,
            "message": "Chat session renamed successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to rename chat session: {str(e)}")

@router.delete("/{chat_id}")
async def delete_chat_session(chat_id: str):
    """Delete a chat session."""
    try:
        success = simple_chat_manager.delete_chat_session(chat_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Chat session not found")
        
        return {
            "success": True,
            "message": "Chat session deleted successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to delete chat session: {str(e)}")