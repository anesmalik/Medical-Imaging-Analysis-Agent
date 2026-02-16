"""
Medical Imaging Analysis Agent - Graph State (Module 5)

Defines the state that flows through the LangGraph workflow.
"""

from typing import Annotated, List, Optional
from dataclasses import dataclass, field

from langgraph.graph.message import add_messages

from schemas.models import (
    ClinicalContext,
    MedicalAnalysis,
    ReviewFeedback,
    Reference,
    AnalysisProgress,
)


@dataclass
class AgentState:
    """
    State that flows through the medical imaging analysis workflow.
    
    Fields are populated as the graph executes:
    1. Input: image_base64, clinical_context
    2. After analyze: initial_analysis
    3. After search: references
    4. After review: review_feedback
    5. After finalize: final_analysis
    """
    
    # ==========================================================================
    # INPUT
    # ==========================================================================
    
    # Base64-encoded image data (required)
    image_base64: str = ""
    
    # Image MIME type
    media_type: str = "image/jpeg"
    
    # Optional clinical context
    clinical_context: Optional[ClinicalContext] = None
    
    # ==========================================================================
    # ANALYSIS STATE
    # ==========================================================================
    
    # Initial analysis from analyzer agent
    initial_analysis: Optional[MedicalAnalysis] = None
    
    # Current analysis (may be updated after reanalysis)
    current_analysis: Optional[MedicalAnalysis] = None
    
    # Final approved analysis
    final_analysis: Optional[MedicalAnalysis] = None
    
    # ==========================================================================
    # LITERATURE
    # ==========================================================================
    
    # PubMed references found
    references: List[Reference] = field(default_factory=list)
    
    # Search queries used
    search_queries: List[str] = field(default_factory=list)
    
    # ==========================================================================
    # REVIEW STATE
    # ==========================================================================
    
    # Feedback from reviewer agent
    review_feedback: Optional[ReviewFeedback] = None
    
    # History of all review feedback (for multi-iteration)
    review_history: List[ReviewFeedback] = field(default_factory=list)
    
    # ==========================================================================
    # CONTROL FLOW
    # ==========================================================================
    
    # Current iteration count (0 = initial, 1+ = reanalysis)
    iteration_count: int = 0
    
    # Whether analysis is approved
    is_approved: bool = False
    
    # ==========================================================================
    # ERROR HANDLING
    # ==========================================================================
    
    # Error message if workflow failed
    error: Optional[str] = None
    
    # Whether workflow completed successfully
    is_complete: bool = False
    
    # ==========================================================================
    # PROGRESS TRACKING (for SSE)
    # ==========================================================================
    
    # List of progress updates for streaming
    progress_updates: List[AnalysisProgress] = field(default_factory=list)
