# Chat session management for CV processing
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid
from app.database.mongodb import get_async_cv_collection

class ChatSessionManager:
    """
    Manages chat sessions for CV processing.
    Each chat session contains its own CVs and processing history.
    """
    
    def __init__(self):
        self.sessions = {}  # In-memory storage for active sessions
    
    async def create_chat_session(self, user_id: Optional[str] = None, chat_name: str = "New Chat") -> str:
        """
        Create a new chat session.
        
        Args:
            user_id: User ID (optional)
            chat_name: Name of the chat session
        
        Returns:
            str: Chat session ID
        """
        chat_id = str(uuid.uuid4())
        
        session_data = {
            "chat_id": chat_id,
            "user_id": user_id,
            "chat_name": chat_name,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "cv_count": 0,
            "cvs": [],  # List of CVs in this chat
            "status": "active"
        }
        
        # Store in memory for fast access
        self.sessions[chat_id] = session_data
        
        # Store in MongoDB Atlas for persistence
        try:
            collection = await get_async_cv_collection()
            await collection.insert_one({
                **session_data,
                "_id": chat_id,
                "type": "chat_session"
            })
        except Exception as e:
            print(f"Warning: Failed to save to MongoDB: {e}")
        
        return chat_id
    
    async def get_chat_session(self, chat_id: str) -> Optional[Dict[str, Any]]:
        """
        Get chat session by ID.
        
        Args:
            chat_id: Chat session ID
        
        Returns:
            dict: Chat session data or None
        """
        # Try memory first
        if chat_id in self.sessions:
            return self.sessions[chat_id]
        
        # Fallback to database
        try:
            collection = await get_async_cv_collection()
            session = await collection.find_one({
                "chat_id": chat_id,
                "type": "chat_session"
            })
            
            if session:
                # Load into memory
                self.sessions[chat_id] = session
                return session
        except Exception as e:
            print(f"Warning: Failed to retrieve from MongoDB: {e}")
        
        return None
    
    async def get_user_chat_sessions(self, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get all chat sessions for a user.
        
        Args:
            user_id: User ID (optional, can be None for anonymous users)
        
        Returns:
            list: List of chat sessions
        """
        try:
            # Return from memory first
            memory_sessions = [session for session in self.sessions.values()]
            if memory_sessions:
                return memory_sessions
            
            # Fallback to database
            collection = await get_async_cv_collection()
            cursor = collection.find({
                "type": "chat_session",
                "status": "active"
            }).sort("updated_at", -1)
            
            sessions = await cursor.to_list(length=100)
            
            # Load into memory for fast access
            for session in sessions:
                self.sessions[session["chat_id"]] = session
            
            return sessions
        except Exception as e:
            print(f"Warning: Failed to get chat sessions: {e}")
            # Return memory sessions as fallback
            return [session for session in self.sessions.values()]
    
    async def update_chat_session(self, chat_id: str, updates: Dict[str, Any]) -> bool:
        """
        Update chat session.
        
        Args:
            chat_id: Chat session ID
            updates: Dictionary of updates
        
        Returns:
            bool: Success status
        """
        updates["updated_at"] = datetime.utcnow()
        
        # Update memory
        if chat_id in self.sessions:
            self.sessions[chat_id].update(updates)
        
        # Update database
        collection = await get_async_cv_collection()
        result = await collection.update_one(
            {"chat_id": chat_id, "type": "chat_session"},
            {"$set": updates}
        )
        
        return result.modified_count > 0
    
    async def add_cv_to_chat(self, chat_id: str, cv_data: Dict[str, Any]) -> bool:
        """
        Add a CV to a chat session.
        
        Args:
            chat_id: Chat session ID
            cv_data: CV processing result data
        
        Returns:
            bool: Success status
        """
        session = await self.get_chat_session(chat_id)
        if not session:
            return False
        
        # Add CV to session
        cv_entry = {
            "cv_id": cv_data["cv_id"],
            "filename": cv_data["filename"],
            "skills": cv_data["skills"],
            "uploaded_at": datetime.utcnow(),
            "processing_status": cv_data.get("processing_status", "success")
        }
        
        updates = {
            "cv_count": session.get("cv_count", 0) + 1,
            "$push": {"cvs": cv_entry}
        }
        
        return await self.update_chat_session(chat_id, updates)
    
    async def delete_chat_session(self, chat_id: str) -> bool:
        """
        Delete (soft delete) a chat session.
        
        Args:
            chat_id: Chat session ID
        
        Returns:
            bool: Success status
        """
        # Mark as deleted
        updates = {
            "status": "deleted",
            "deleted_at": datetime.utcnow()
        }
        
        # Remove from memory
        if chat_id in self.sessions:
            del self.sessions[chat_id]
        
        return await self.update_chat_session(chat_id, updates)
    
    async def rename_chat_session(self, chat_id: str, new_name: str) -> bool:
        """
        Rename a chat session.
        
        Args:
            chat_id: Chat session ID
            new_name: New chat name
        
        Returns:
            bool: Success status
        """
        return await self.update_chat_session(chat_id, {"chat_name": new_name})

# Global instance
chat_manager = ChatSessionManager()