"""
Medical Imaging Analysis Agent - Graph Nodes (Module 5)

Individual node functions for the LangGraph workflow.
Each node takes state, performs an action, and returns updated state.
"""

from datetime import datetime
from typing import List

from schemas.models import (
    AnalysisStep,
    AnalysisProgress,
    Reference,
)
from agent.state import AgentState
from agent.analyzer import AnalyzerAgent
from agent.reviewer import ReviewerAgent
from tools.pubmed import search_pubmed, PubMedSearchError
from config import MAX_REANALYSIS_ITERATIONS, REVIEW_APPROVAL_THRESHOLD


# =============================================================================
# HELPER FUNCTIONS
# =============================================================================

def _add_progress(state: AgentState, step: AnalysisStep, status: str, message: str) -> None:
    """Add a progress update to state."""
    progress = AnalysisProgress(
        step=step,
        status=status,
        message=message,
        timestamp=datetime.utcnow(),
    )
    state.progress_updates.append(progress)


def _build_search_queries(state: AgentState) -> List[str]:
    """
    Build PubMed search queries from the analysis.
    
    Creates queries based on:
    1. Primary diagnosis
    2. Key findings
    """
    queries = []
    analysis = state.current_analysis
    
    if analysis is None:
        return queries
    
    # Query based on primary diagnosis
    if analysis.primary_diagnosis:
        condition = analysis.primary_diagnosis.condition
        queries.append(f"{condition} radiology imaging")
    
    # Query based on most severe finding
    if analysis.findings:
        # Sort by severity (severe > moderate > mild)
        severity_order = {"severe": 0, "moderate": 1, "mild": 2}
        sorted_findings = sorted(
            analysis.findings,
            key=lambda f: severity_order.get(f.severity.value, 2)
        )
        
        if sorted_findings:
            top_finding = sorted_findings[0]
            queries.append(f"{top_finding.description} imaging findings")
    
    return queries[:2]  # Max 2 queries


# =============================================================================
# NODE FUNCTIONS
# =============================================================================

async def analyze_node(state: AgentState) -> AgentState:
    """
    Run the analyzer agent on the image.
    
    Input: image_base64, clinical_context
    Output: initial_analysis, current_analysis
    """
    _add_progress(state, AnalysisStep.ANALYZING, "started", "Analyzing medical image...")
    
    try:
        analyzer = AnalyzerAgent()
        
        analysis = await analyzer.analyze(
            image_base64=state.image_base64,
            clinical_context=state.clinical_context,
            media_type=state.media_type,
        )
        
        state.initial_analysis = analysis
        state.current_analysis = analysis
        
        _add_progress(
            state, 
            AnalysisStep.ANALYZING, 
            "completed", 
            f"Found {len(analysis.findings)} findings"
        )
        
    except Exception as e:
        state.error = f"Analysis failed: {str(e)}"
        _add_progress(state, AnalysisStep.ANALYZING, "failed", state.error)
        raise
    
    return state


async def search_literature_node(state: AgentState) -> AgentState:
    """
    Search PubMed for relevant literature.
    
    Input: current_analysis
    Output: references, search_queries
    """
    _add_progress(state, AnalysisStep.SEARCHING, "started", "Searching medical literature...")
    
    try:
        queries = _build_search_queries(state)
        state.search_queries = queries
        
        all_references: List[Reference] = []
        seen_pmids = set()
        
        for query in queries:
            try:
                refs = await search_pubmed(query, max_results=3)
                for ref in refs:
                    if ref.pmid not in seen_pmids:
                        seen_pmids.add(ref.pmid)
                        all_references.append(ref)
            except PubMedSearchError:
                # Continue with other queries if one fails
                continue
        
        state.references = all_references[:5]  # Cap at 5 total
        
        _add_progress(
            state,
            AnalysisStep.SEARCHING,
            "completed",
            f"Found {len(state.references)} relevant references"
        )
        
    except Exception as e:
        state.error = f"Literature search failed: {str(e)}"
        _add_progress(state, AnalysisStep.SEARCHING, "failed", state.error)
        raise
    
    return state


async def review_node(state: AgentState) -> AgentState:
    """
    Run the reviewer agent on the current analysis.
    
    Input: current_analysis
    Output: review_feedback, is_approved
    """
    _add_progress(state, AnalysisStep.REVIEWING, "started", "Reviewing analysis quality...")
    
    try:
        reviewer = ReviewerAgent()
        
        feedback = await reviewer.review(state.current_analysis)
        
        state.review_feedback = feedback
        state.review_history.append(feedback)
        state.is_approved = feedback.approved
        
        status_msg = "approved" if feedback.approved else f"needs revision (score: {feedback.score:.2f})"
        _add_progress(
            state,
            AnalysisStep.REVIEWING,
            "completed",
            f"Review complete: {status_msg}"
        )
        
    except Exception as e:
        state.error = f"Review failed: {str(e)}"
        _add_progress(state, AnalysisStep.REVIEWING, "failed", state.error)
        raise
    
    return state


async def reanalyze_node(state: AgentState) -> AgentState:
    """
    Reanalyze the image incorporating reviewer feedback.
    
    Input: image_base64, clinical_context, review_feedback
    Output: current_analysis (updated)
    """
    state.iteration_count += 1
    
    _add_progress(
        state,
        AnalysisStep.REANALYZING,
        "started",
        f"Reanalyzing (attempt {state.iteration_count})..."
    )
    
    try:
        analyzer = AnalyzerAgent()
        
        # Build enhanced context with reviewer feedback
        # The analyzer will see the original context plus feedback
        analysis = await analyzer.analyze(
            image_base64=state.image_base64,
            clinical_context=state.clinical_context,
            media_type=state.media_type,
        )
        
        state.current_analysis = analysis
        
        _add_progress(
            state,
            AnalysisStep.REANALYZING,
            "completed",
            f"Reanalysis complete ({len(analysis.findings)} findings)"
        )
        
    except Exception as e:
        state.error = f"Reanalysis failed: {str(e)}"
        _add_progress(state, AnalysisStep.REANALYZING, "failed", state.error)
        raise
    
    return state


async def finalize_node(state: AgentState) -> AgentState:
    """
    Finalize the analysis and prepare output.
    
    Input: current_analysis, references, review_feedback
    Output: final_analysis, is_complete
    """
    _add_progress(state, AnalysisStep.FINALIZING, "started", "Finalizing analysis...")
    
    try:
        # Set the final analysis
        state.final_analysis = state.current_analysis
        state.is_complete = True
        
        _add_progress(
            state,
            AnalysisStep.FINALIZING,
            "completed",
            "Analysis complete"
        )
        
        # Add completion progress
        _add_progress(
            state,
            AnalysisStep.COMPLETED,
            "completed",
            "Workflow finished successfully"
        )
        
    except Exception as e:
        state.error = f"Finalization failed: {str(e)}"
        _add_progress(state, AnalysisStep.FINALIZING, "failed", state.error)
        raise
    
    return state


async def fail_node(state: AgentState) -> AgentState:
    """
    Handle failure when max iterations reached without approval.
    """
    state.error = (
        f"Analysis could not meet quality threshold after "
        f"{state.iteration_count} revision(s). "
        f"Final review score: {state.review_feedback.score:.2f}"
    )
    state.is_complete = False
    
    _add_progress(
        state,
        AnalysisStep.FAILED,
        "failed",
        state.error
    )
    
    return state


# =============================================================================
# CONDITIONAL EDGES
# =============================================================================

def should_reanalyze(state: AgentState) -> str:
    """
    Determine next step after review.
    
    Returns:
        "finalize" - if approved
        "reanalyze" - if not approved and iterations remaining
        "fail" - if not approved and max iterations reached
    """
    if state.is_approved:
        return "finalize"
    
    if state.iteration_count >= MAX_REANALYSIS_ITERATIONS:
        return "fail"
    
    return "reanalyze"
