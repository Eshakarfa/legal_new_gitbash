"""
Legal Research API Endpoints

This module provides API endpoints for the AI Legal Research Assistant:
1. POST /legal-research/conduct - Main research endpoint
2. POST /legal-research/chat - Follow-up chat endpoint
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import tempfile
import os
import logging

from services.legal_research_orchestrator import LegalResearchOrchestrator
from services.research_chat_service import ResearchChatService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/legal-research", tags=["Legal Research"])

# Service instances
orchestrator = None
chat_service = None


def get_orchestrator():
    """Get or create orchestrator instance."""
    global orchestrator
    if orchestrator is None:
        orchestrator = LegalResearchOrchestrator()
    return orchestrator


def get_chat_service():
    """Get or create chat service instance."""
    global chat_service
    if chat_service is None:
        chat_service = ResearchChatService()
    return chat_service


# Request/Response Models
class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    session_id: str
    question: str
    chat_history: Optional[List[ChatMessage]] = []


class ChatResponse(BaseModel):
    answer: str
    chat_history: List[Dict[str, str]]
    sources_referenced: Optional[List[Dict]] = []
    error: Optional[str] = None


class ResearchResponse(BaseModel):
    session_id: str
    report_markdown: str
    metadata: Dict[str, Any]
    sources: Dict[str, Any]
    research_plan: Dict[str, Any]
    error: Optional[str] = None


@router.post("/conduct", response_model=ResearchResponse)
async def conduct_research(
    query: str = Form(..., description="Research query"),
    case_context: Optional[str] = Form(None, description="Optional case context"),
    files: Optional[List[UploadFile]] = File(None, description="Optional PDF/image files")
):
    """
    Conduct 4-phase legal research.
    
    Phases:
    1. Understanding (process files with Gemini multimodal)
    2. Planning (create research strategy)
    3. Execution (IndianKanoon + Web research in parallel)
    4. Synthesis (generate comprehensive report)
    
    Returns:
        ResearchResponse with report, metadata, sources, and session_id for follow-up chat
    """
    logger.info(f"Received research request: query='{query[:100]}...', files={len(files) if files else 0}")
    
    file_paths = []
    
    try:
        # Save uploaded files temporarily
        if files:
            for file in files:
                if file.filename:
                    # Get file extension
                    suffix = os.path.splitext(file.filename)[1]
                    
                    # Validate file type
                    allowed_extensions = ['.pdf', '.png', '.jpg', '.jpeg', '.gif', '.webp']
                    if suffix.lower() not in allowed_extensions:
                        logger.warning(f"Skipping unsupported file type: {file.filename}")
                        continue
                    
                    # Create temp file
                    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                        content = await file.read()
                        tmp.write(content)
                        file_paths.append(tmp.name)
                        logger.info(f"Saved temp file: {tmp.name}")
        
        # Execute research
        orch = get_orchestrator()
        
        result = await orch.conduct_research(
            query=query,
            case_context=case_context,
            file_paths=file_paths if file_paths else None
        )
        
        logger.info(f"Research completed. Session ID: {result.get('session_id')}")
        
        return ResearchResponse(
            session_id=result.get('session_id', ''),
            report_markdown=result.get('report_markdown', ''),
            metadata=result.get('metadata', {}),
            sources=result.get('sources', {}),
            research_plan=result.get('research_plan', {}),
            error=result.get('error')
        )
        
    except Exception as e:
        logger.error(f"Research failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Research failed: {str(e)}"
        )
    
    finally:
        # Clean up temp files
        for path in file_paths:
            try:
                os.unlink(path)
                logger.info(f"Cleaned up temp file: {path}")
            except Exception as e:
                logger.warning(f"Failed to clean up temp file {path}: {e}")


@router.post("/chat", response_model=ChatResponse)
async def chat_followup(request: ChatRequest):
    """
    Handle follow-up questions about completed research.
    
    Requires a valid session_id from a previous /conduct call.
    Maintains conversation context and provides citations.
    
    Args:
        request: ChatRequest with session_id, question, and optional chat_history
        
    Returns:
        ChatResponse with answer and updated chat_history
    """
    logger.info(f"Received chat request: session={request.session_id}, question='{request.question[:100]}...'")
    
    try:
        # Get research session
        orch = get_orchestrator()
        session = orch.get_session(request.session_id)
        
        if not session:
            raise HTTPException(
                status_code=404,
                detail=f"Research session not found: {request.session_id}. Please conduct new research first."
            )
        
        # Convert chat history from request
        chat_history = [
            {'role': msg.role, 'content': msg.content}
            for msg in (request.chat_history or [])
        ]
        
        # Get chat service and answer question
        svc = get_chat_service()
        result = await svc.answer_followup(
            question=request.question,
            research_context=session,
            chat_history=chat_history
        )
        
        # Update session chat history
        orch.update_session_chat_history(
            request.session_id,
            result.get('chat_history', [])
        )
        
        logger.info(f"Chat response generated: {len(result.get('answer', ''))} characters")
        
        return ChatResponse(
            answer=result.get('answer', ''),
            chat_history=result.get('chat_history', []),
            sources_referenced=result.get('sources_referenced', []),
            error=result.get('error')
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Chat failed: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Chat failed: {str(e)}"
        )


@router.get("/session/{session_id}")
async def get_session_info(session_id: str):
    """
    Get information about a research session.
    
    Returns session metadata without full content.
    """
    orch = get_orchestrator()
    session = orch.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )
    
    return {
        'session_id': session_id,
        'query': session.get('query', ''),
        'created_at': session.get('created_at', ''),
        'chat_messages': len(session.get('chat_history', [])),
        'has_file_analysis': session.get('file_analysis') is not None,
        'cases_found': len(session.get('ik_results', {}).get('cases_found', {})),
        'web_sources': len(session.get('web_results', {}).get('verified_sources', []))
    }


@router.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """
    Delete a research session.
    
    Cleans up stored session data.
    """
    orch = get_orchestrator()
    session = orch.get_session(session_id)
    
    if not session:
        raise HTTPException(
            status_code=404,
            detail=f"Session not found: {session_id}"
        )
    
    # Delete session
    if session_id in orch._sessions:
        del orch._sessions[session_id]
    
    logger.info(f"Deleted session: {session_id}")
    
    return {'message': f'Session {session_id} deleted successfully'}


@router.post("/cleanup")
async def cleanup_old_sessions(max_age_hours: int = 24):
    """
    Clean up sessions older than specified hours.
    
    Args:
        max_age_hours: Maximum age in hours (default 24)
    """
    orch = get_orchestrator()
    
    before_count = len(orch._sessions)
    orch.cleanup_old_sessions(max_age_hours)
    after_count = len(orch._sessions)
    
    cleaned = before_count - after_count
    
    logger.info(f"Cleaned up {cleaned} old sessions")
    
    return {
        'cleaned': cleaned,
        'remaining': after_count
    }
