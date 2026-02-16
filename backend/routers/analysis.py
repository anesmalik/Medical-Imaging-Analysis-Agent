"""
Medical Imaging Analysis Agent - Analysis Router (Module 6)

REST API endpoints for medical image analysis.

Endpoints:
- POST /api/analyze - Start analysis, return ID
- GET /api/analyze/{id}/stream - SSE progress stream
- GET /api/analyze/{id} - Get final result
"""

import asyncio
import base64
import uuid
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from schemas.models import (
    ClinicalContext,
    MedicalAnalysis,
    ReviewFeedback,
    Reference,
    AnalysisProgress,
    AnalysisStep,
)
from agent.graph import run_analysis_with_streaming
from agent.state import AgentState


router = APIRouter(prefix="/api/analyze", tags=["analysis"])


# =============================================================================
# IN-MEMORY STORAGE
# =============================================================================

# Storage for analysis results {analysis_id: AgentState}
_analysis_store: dict[str, AgentState] = {}

# Storage for progress updates {analysis_id: list[AnalysisProgress]}
_progress_store: dict[str, list[AnalysisProgress]] = {}

# Storage for analysis status {analysis_id: "pending" | "running" | "completed" | "failed"}
_status_store: dict[str, str] = {}


# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class AnalysisStartResponse(BaseModel):
    """Response when starting an analysis."""
    analysis_id: str
    message: str


class AnalysisStatusResponse(BaseModel):
    """Response for analysis status check."""
    analysis_id: str
    status: str
    progress: list[dict]
    result: Optional[dict] = None
    error: Optional[str] = None


class AnalysisResultResponse(BaseModel):
    """Response with full analysis result."""
    analysis_id: str
    status: str
    analysis: Optional[MedicalAnalysis] = None
    references: list[Reference] = []
    review_feedback: Optional[ReviewFeedback] = None
    error: Optional[str] = None


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def _parse_clinical_context(
    age: Optional[int],
    sex: Optional[str],
    symptoms: Optional[str],
    duration: Optional[str],
    relevant_history: Optional[str],
    reason_for_exam: Optional[str],
) -> Optional[ClinicalContext]:
    """Parse form fields into ClinicalContext."""
    # Check if any context provided
    has_context = any([age, sex, symptoms, duration, relevant_history, reason_for_exam])
    
    if not has_context:
        return None
    
    return ClinicalContext(
        age=age,
        sex=sex,
        symptoms=[s.strip() for s in symptoms.split(",")] if symptoms else [],
        duration=duration,
        relevant_history=[h.strip() for h in relevant_history.split(",")] if relevant_history else [],
        reason_for_exam=reason_for_exam,
    )


async def _run_analysis_task(
    analysis_id: str,
    image_base64: str,
    media_type: str,
    clinical_context: Optional[ClinicalContext],
):
    """Background task to run analysis."""
    _status_store[analysis_id] = "running"
    _progress_store[analysis_id] = []
    
    try:
        final_state = None
        
        async for state in run_analysis_with_streaming(
            image_base64=image_base64,
            clinical_context=clinical_context,
            media_type=media_type,
        ):
            final_state = state
            # Store progress updates
            if isinstance(state, dict):
                if state.get("progress_updates"):
                    _progress_store[analysis_id] = list(state["progress_updates"])
            elif hasattr(state, 'progress_updates'):
                _progress_store[analysis_id] = list(state.progress_updates)
        
        if final_state:
            _analysis_store[analysis_id] = final_state

            is_complete = final_state.get("is_complete") if isinstance(final_state, dict) else final_state.is_complete
            error = final_state.get("error") if isinstance(final_state, dict) else final_state.error

            if is_complete:
                _status_store[analysis_id] = "completed"
            elif error:
                _status_store[analysis_id] = "failed"
            else:
                _status_store[analysis_id] = "failed"
                
    except Exception as e:
        _status_store[analysis_id] = "failed"
        # Create error state
        error_state = AgentState(
            image_base64=image_base64,
            error=str(e),
        )
        _analysis_store[analysis_id] = error_state


# =============================================================================
# ENDPOINTS
# =============================================================================

@router.post("", response_model=AnalysisStartResponse)
async def start_analysis(
    image: UploadFile = File(..., description="Medical image file"),
    age: Optional[int] = Form(None, description="Patient age"),
    sex: Optional[str] = Form(None, description="Patient sex (male/female/other)"),
    symptoms: Optional[str] = Form(None, description="Comma-separated symptoms"),
    duration: Optional[str] = Form(None, description="Duration of symptoms"),
    relevant_history: Optional[str] = Form(None, description="Comma-separated medical history"),
    reason_for_exam: Optional[str] = Form(None, description="Reason for exam"),
):
    """
    Start a new medical image analysis.
    
    Upload an image and optionally provide clinical context.
    Returns an analysis ID to track progress.
    """
    # Validate file type
    content_type = image.content_type or "image/jpeg"
    if not content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail="File must be an image (JPEG, PNG, etc.)"
        )
    
    # Read and encode image
    image_bytes = await image.read()
    image_base64 = base64.b64encode(image_bytes).decode("utf-8")
    
    # Parse clinical context
    clinical_context = _parse_clinical_context(
        age=age,
        sex=sex,
        symptoms=symptoms,
        duration=duration,
        relevant_history=relevant_history,
        reason_for_exam=reason_for_exam,
    )
    
    # Generate analysis ID
    analysis_id = str(uuid.uuid4())
    
    # Initialize status
    _status_store[analysis_id] = "pending"
    
    # Start background task
    asyncio.create_task(
        _run_analysis_task(
            analysis_id=analysis_id,
            image_base64=image_base64,
            media_type=content_type,
            clinical_context=clinical_context,
        )
    )
    
    return AnalysisStartResponse(
        analysis_id=analysis_id,
        message="Analysis started. Use the analysis ID to track progress."
    )


@router.get("/{analysis_id}/stream")
async def stream_progress(analysis_id: str):
    """
    Stream analysis progress via Server-Sent Events (SSE).
    
    Connect to this endpoint to receive real-time progress updates.
    """
    if analysis_id not in _status_store:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    async def event_generator():
        last_count = 0
        
        while True:
            status = _status_store.get(analysis_id, "unknown")
            progress = _progress_store.get(analysis_id, [])
            
            # Send new progress updates
            for update in progress[last_count:]:
                data = {
                    "step": update.step.value,
                    "status": update.status,
                    "message": update.message,
                    "timestamp": update.timestamp.isoformat(),
                }
                yield f"data: {str(data)}\n\n"
            
            last_count = len(progress)
            
            # Check if done
            if status in ("completed", "failed"):
                yield f"data: {{\"status\": \"{status}\", \"done\": true}}\n\n"
                break
            
            await asyncio.sleep(0.5)
    
    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/{analysis_id}/status", response_model=AnalysisStatusResponse)
async def get_status(analysis_id: str):
    """
    Get current analysis status and progress.
    """
    if analysis_id not in _status_store:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    status = _status_store[analysis_id]
    progress = _progress_store.get(analysis_id, [])
    state = _analysis_store.get(analysis_id)
    
    response = AnalysisStatusResponse(
        analysis_id=analysis_id,
        status=status,
        progress=[
            {
                "step": p.step.value,
                "status": p.status,
                "message": p.message,
            }
            for p in progress
        ],
    )
    
    if state and state.error:
        response.error = state.error
    
    return response


@router.get("/{analysis_id}", response_model=AnalysisResultResponse)
async def get_result(analysis_id: str):
    """
    Get the final analysis result.
    
    Returns 404 if analysis not found, or partial result if still running.
    """
    if analysis_id not in _status_store:
        raise HTTPException(status_code=404, detail="Analysis not found")
    
    status = _status_store[analysis_id]
    state = _analysis_store.get(analysis_id)
    
    response = AnalysisResultResponse(
        analysis_id=analysis_id,
        status=status,
    )
    
    if state:
        if isinstance(state, dict):
            response.analysis = state.get("final_analysis")
            response.references = state.get("references") or []
            response.review_feedback = state.get("review_feedback")
            if state.get("error"):
                response.error = state.get("error")
        else:
            if state.final_analysis:
                response.analysis = state.final_analysis
            response.references = state.references or []
            response.review_feedback = state.review_feedback
            if state.error:
                response.error = state.error
    
    return response
