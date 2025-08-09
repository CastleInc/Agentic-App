from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class Message(BaseModel):
    conversation_id: str
    sender: str  # "user" or "genai"
    content: str
    tool_used: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class Conversation(BaseModel):
    id: str
    topic: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class KnowledgeDoc(BaseModel):
    doc_id: str
    content: str
    source: str
    embedding: Optional[List[float]] = None  # for vector search
