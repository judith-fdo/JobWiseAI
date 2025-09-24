# CV processing API routes with in-memory processing and FAISS storage
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Optional, List
from app.services.cv_processing_service import CVProcessingService
from app.services.cv_embeddings_service import CVEmbeddingsService
from app.database import mongodb

router = APIRouter()

# Initialize services
cv_processor = CVProcessingService()
embeddings_service = CVEmbeddingsService()

@router.post("/process")
async def process_cv(
    file: UploadFile = File(...),
    user_id: Optional[str] = None
):
    """
    Process a CV file completely in-memory: extract text, generate embeddings, store in FAISS.
    No permanent file storage - file is processed and discarded.
    
    Args:
        file: The uploaded CV file (PDF, DOCX)
        user_id: Optional user ID to associate with the CV
    
    Returns:
        dict: Processing results including extracted skills and similarity matches
    """
    # Validate file type
    allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")
    
    try:
        # Read file content into memory
        file_content = await file.read()
        
        # Process CV completely in-memory
        result = cv_processor.process_cv(file_content, file.filename, user_id)
        
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        
        # Extract embeddings if available
        embeddings = result.pop("embeddings", None)
        
        # Store embeddings in FAISS if generated successfully
        if embeddings is not None:
            embeddings_service.add_cv_embedding(
                cv_id=result["cv_id"],
                embeddings=embeddings,
                metadata=result
            )
            result["stored_in_faiss"] = True
            
            # Find similar CVs
            similar_cvs = embeddings_service.search_similar_cvs(embeddings, k=5)
            result["similar_cvs"] = [
                {
                    "cv_id": cv_id,
                    "similarity_score": float(score),
                    "skills": metadata.get("skills", {}),  # Now it's a dict
                    "filename": metadata.get("filename", "unknown")
                }
                for cv_id, score, metadata in similar_cvs
                if cv_id != result["cv_id"]  # Exclude the current CV
            ]
        else:
            result["stored_in_faiss"] = False
            result["similar_cvs"] = []
        
        # Store minimal metadata in MongoDB (optional)
        if user_id:
            await mongodb.store_cv_session({
                "cv_id": result["cv_id"],
                "user_id": user_id,
                "filename": file.filename,
                "skills": result["skills"],
                "processing_status": "completed",
                "has_embeddings": embeddings is not None
            })
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to process CV: {str(e)}")

@router.get("/similar/{cv_id}")
async def get_similar_cvs(cv_id: str, limit: int = 5):
    """
    Get CVs similar to the specified CV ID.
    
    Args:
        cv_id: The CV ID to find similarities for
        limit: Maximum number of similar CVs to return
    
    Returns:
        dict: List of similar CVs with similarity scores
    """
    # Get CV metadata
    cv_metadata = embeddings_service.get_cv_by_id(cv_id)
    if not cv_metadata:
        raise HTTPException(status_code=404, detail="CV not found")
    
    # Get similar CVs (this would require stored embeddings)
    # For now, return basic info
    similar_cvs = embeddings_service.search_similar_cvs(
        # Note: We'd need to store embeddings to do this properly
        # This is a placeholder implementation
        query_embeddings=None,  # Would need actual embeddings
        k=limit
    )
    
    return {
        "cv_id": cv_id,
        "similar_cvs": similar_cvs,
        "total_found": len(similar_cvs)
    }

@router.get("/stats")
async def get_cv_stats():
    """
    Get statistics about processed CVs.
    
    Returns:
        dict: Statistics about the CV embeddings database
    """
    stats = embeddings_service.get_stats()
    return {
        "message": "CV Processing Statistics",
        **stats
    }

@router.post("/search")
async def search_cvs_by_skills(skills: List[str], limit: int = 10):
    """
    Search for CVs that match the specified skills.
    
    Args:
        skills: List of skills to search for
        limit: Maximum number of CVs to return
    
    Returns:
        dict: Matching CVs with relevance scores
    """
    if not skills:
        raise HTTPException(status_code=400, detail="At least one skill must be provided")
    
    try:
        # Generate embeddings for the skills query
        skills_text = " ".join(skills)
        query_embeddings = cv_processor.embedding_model.encode(f"Skills: {skills_text}")
        
        # Search for similar CVs
        similar_cvs = embeddings_service.search_similar_cvs(query_embeddings, k=limit)
        
        return {
            "query_skills": skills,
            "matching_cvs": [
                {
                    "cv_id": cv_id,
                    "relevance_score": float(score),
                    "matched_skills": [
                        skill for skill_category in metadata.get("skills", {}).values()
                        for skill in skill_category
                        if any(query_skill.lower() in skill.lower() for query_skill in skills)
                    ],
                    "all_skills": metadata.get("skills", []),
                    "filename": metadata.get("filename", "unknown")
                }
                for cv_id, score, metadata in similar_cvs
            ],
            "total_found": len(similar_cvs)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@router.delete("/{cv_id}")
async def delete_cv(cv_id: str):
    """
    Delete a CV from the embeddings database.
    
    Args:
        cv_id: The CV ID to delete
    
    Returns:
        dict: Deletion status
    """
    success = embeddings_service.remove_cv(cv_id)
    
    if not success:
        raise HTTPException(status_code=404, detail="CV not found")
    
    return {
        "message": f"CV {cv_id} has been deleted",
        "cv_id": cv_id
    }