# Simplified chat session manager without MongoDB for now
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid

class SimpleChatSessionManager:
    """
    Simplified in-memory chat session manager.
    """
    
    def __init__(self):
        self.sessions = {}  # In-memory storage only
    
    def create_chat_session(self, user_id: Optional[str] = None, chat_name: str = "New Chat") -> str:
        """Create a new chat session (sync version)."""
        chat_id = str(uuid.uuid4())
        
        session_data = {
            "chat_id": chat_id,
            "user_id": user_id,
            "chat_name": chat_name,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "cv_count": 0,
            "cvs": [],
            "status": "active"
        }
        
        self.sessions[chat_id] = session_data
        return chat_id
    
    def get_chat_session(self, chat_id: str) -> Optional[Dict[str, Any]]:
        """Get chat session by ID."""
        return self.sessions.get(chat_id)
    
    def get_user_chat_sessions(self, user_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Get all chat sessions."""
        return list(self.sessions.values())
    
    def add_cv_to_chat(self, chat_id: str, cv_data: Dict[str, Any]) -> bool:
        """Add CV to chat session."""
        if chat_id in self.sessions:
            self.sessions[chat_id]["cvs"].append(cv_data)
            self.sessions[chat_id]["cv_count"] = len(self.sessions[chat_id]["cvs"])
            self.sessions[chat_id]["updated_at"] = datetime.utcnow()
            return True
        return False
    
    def rename_chat_session(self, chat_id: str, new_name: str) -> bool:
        """Rename chat session."""
        if chat_id in self.sessions:
            self.sessions[chat_id]["chat_name"] = new_name
            self.sessions[chat_id]["updated_at"] = datetime.utcnow()
            return True
        return False
    
    def delete_chat_session(self, chat_id: str) -> bool:
        """Delete chat session."""
        if chat_id in self.sessions:
            del self.sessions[chat_id]
            return True
        return False

# Global instance
simple_chat_manager = SimpleChatSessionManager()