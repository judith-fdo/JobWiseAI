# CV parsing API route
import os
import uuid
from fastapi import APIRouter, UploadFile, File, HTTPException
from typing import Optional
import shutil
from pathlib import Path

router = APIRouter()

# Define upload directory
UPLOAD_DIR = Path("data/raw/cv_uploads")

# Create directory if it doesn't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("/cv/upload")
async def upload_cv(
    file: UploadFile = File(...),
    user_id: Optional[str] = None
):
    """
    Upload a CV file (PDF, DOCX) and store it on the server.
    
    Args:
        file: The uploaded CV file
        user_id: Optional user ID to associate with the CV
    
    Returns:
        dict: Information about the uploaded file
    """
    # Validate file type
    allowed_types = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX files are allowed")
    
    # Generate unique filename
    file_id = str(uuid.uuid4())
    file_extension = os.path.splitext(file.filename)[1]
    filename = f"{file_id}{file_extension}"
    file_path = UPLOAD_DIR / filename
    
    # Save file to disk
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload file: {str(e)}")
    finally:
        file.file.close()
    
    # Return file information
    return {
        "filename": filename,
        "original_filename": file.filename,
        "content_type": file.content_type,
        "file_id": file_id,
        "user_id": user_id,
        "status": "success"
    }

@router.post('/parse')
async def parse_cv(file_id_data: dict):
    """
    Parse an uploaded CV file to extract structured information.
    
    Args:
        file_id_data: Dictionary containing the file_id of the uploaded CV file
    
    Returns:
        dict: Parsed CV information
    """
    file_id = file_id_data.get('file_id')
    if not file_id:
        raise HTTPException(status_code=400, detail="file_id is required")
    # Import inside the function to avoid circular imports
    from app.services.cv_parser import CVParser
    
    try:
        parser = CVParser()
        cv_data = parser.parse_cv(file_id)
        return {'parsed_cv': cv_data, 'file_id': file_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to parse CV: {str(e)}")
