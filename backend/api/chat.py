from fastapi import APIRouter, HTTPException, BackgroundTasks
from models.chat import (
    ChatInitializeRequest, ChatInitializeResponse,
    ChatAskRequest, ChatAskResponse,
    ChatClearCacheResponse
)
import logging

logger = logging.getLogger(__name__)

router = APIRouter()

# This will be injected from main.py
rag_service = None

@router.post("/chat/initialize", response_model=ChatInitializeResponse)
async def initialize_chat(request: ChatInitializeRequest, background_tasks: BackgroundTasks):
    """
    Initialize Q&A for a specific case by fetching and preparing the judgment.
    This may take 10-30 seconds for first-time initialization.
    """
    try:
        case_id = request.case_id
        logger.info(f"Initializing chat for case: {case_id}")
        
        if not rag_service:
            raise HTTPException(status_code=503, detail="RAG service not available")
        
        # Prepare judgment (this is the heavy operation)
        result = rag_service.prepare_judgment_for_qa(case_id)
        
        return ChatInitializeResponse(
            status=result["status"],
            message=result["message"],
            chunks_count=result.get("chunks_count"),
            docid=result.get("docid"),
            title=result.get("title")
        )
        
    except HTTPException:
        raise
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error initializing chat for case {request.case_id}: {error_msg}")
        
        # Check for specific error types
        if "not found" in error_msg.lower():
            raise HTTPException(status_code=404, detail=error_msg)
        elif "authentication" in error_msg.lower() or "api" in error_msg.lower():
            raise HTTPException(status_code=502, detail=f"Error fetching judgment: {error_msg}")
        else:
            raise HTTPException(status_code=500, detail=f"Error preparing judgment: {error_msg}")

@router.post("/chat/ask", response_model=ChatAskResponse)
async def ask_question(request: ChatAskRequest):
    """
    Ask a question about a specific judgment using RAG.
    """
    try:
        case_id = request.case_id
        question = request.question
        chat_history = request.chat_history
        
        logger.info(f"Asking question for case {case_id}: {question[:100]}...")
        
        if not rag_service:
            raise HTTPException(status_code=503, detail="RAG service not available")
        
        # Convert chat_history to dict format if needed
        history_dicts = None
        if chat_history:
            history_dicts = [msg.model_dump() for msg in chat_history]
        
        # Get answer using RAG
        result = rag_service.ask_question(
            case_id=case_id,
            question=question,
            chat_history=history_dicts
        )
        
        return ChatAskResponse(
            answer=result["answer"],
            references=result["references"],
            question=result["question"],
            timestamp=result["timestamp"],
            has_sufficient_context=result.get("has_sufficient_context", True)
        )
        
    except HTTPException:
        raise
    
    except Exception as e:
        error_msg = str(e)
        logger.error(f"Error answering question for case {request.case_id}: {error_msg}")
        
        # Check for specific error types
        if "not prepared" in error_msg.lower():
            raise HTTPException(
                status_code=400,
                detail="Judgment not prepared. Please initialize chat first."
            )
        elif "quota" in error_msg.lower() or "rate" in error_msg.lower():
            raise HTTPException(
                status_code=429,
                detail="AI service temporarily overloaded. Please try again in a moment."
            )
        else:
            raise HTTPException(status_code=500, detail=f"Error generating answer: {error_msg}")

@router.delete("/chat/cache/{case_id}", response_model=ChatClearCacheResponse)
async def clear_cache(case_id: str):
    """
    Manually clear cached judgment data for a specific case.
    """
    try:
        logger.info(f"Clearing cache for case: {case_id}")
        
        if not rag_service:
            raise HTTPException(status_code=503, detail="RAG service not available")
        
        success = rag_service.clear_cache(case_id)
        
        if success:
            return ChatClearCacheResponse(
                status="success",
                message=f"Cache cleared for case {case_id}"
            )
        else:
            return ChatClearCacheResponse(
                status="error",
                message=f"No cache found for case {case_id}"
            )
            
    except Exception as e:
        logger.error(f"Error clearing cache for case {case_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Error clearing cache: {str(e)}")
