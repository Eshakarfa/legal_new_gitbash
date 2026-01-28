from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

# ========== Request Models ==========

class ChatInitializeRequest(BaseModel):
    """Request to initialize chat for a case"""
    case_id: str = Field(..., description="Unique case identifier")

class ChatInitializeResponse(BaseModel):
    """Response after initializing chat"""
    status: str = Field(..., description="Status: ready, processing, or error")
    message: str = Field(..., description="Human-readable status message")
    chunks_count: Optional[int] = Field(None, description="Number of chunks created")
    docid: Optional[str] = Field(None, description="Indian Kanoon document ID")
    title: Optional[str] = Field(None, description="Case title")
    error: Optional[str] = Field(None, description="Error message if status is error")

class ChatMessage(BaseModel):
    """Individual chat message"""
    role: str = Field(..., description="Message role: user or assistant")
    content: str = Field(..., description="Message content")
    timestamp: Optional[datetime] = Field(default_factory=datetime.utcnow)

class ChatAskRequest(BaseModel):
    """Request to ask a question"""
    case_id: str = Field(..., description="Unique case identifier")
    question: str = Field(..., min_length=3, max_length=1000, description="User's question")
    chat_history: Optional[List[ChatMessage]] = Field(None, description="Previous conversation history")

class ChunkReference(BaseModel):
    """Reference to a relevant chunk"""
    chunk_id: str = Field(..., description="Unique chunk identifier")
    chunk_text: str = Field(..., description="Relevant text excerpt from chunk")
    similarity_score: float = Field(..., ge=0.0, le=1.0, description="Cosine similarity score")
    chunk_index: int = Field(..., description="Index position in full judgment")

class ChatAskResponse(BaseModel):
    """Response with answer to question"""
    answer: str = Field(..., description="AI-generated answer")
    references: List[ChunkReference] = Field(default_factory=list, description="Relevant chunks used")
    question: str = Field(..., description="Original question")
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    has_sufficient_context: bool = Field(True, description="Whether sufficient context was found")

class ChatClearCacheResponse(BaseModel):
    """Response after clearing cache"""
    status: str = Field(..., description="success or error")
    message: str = Field(..., description="Result message")
