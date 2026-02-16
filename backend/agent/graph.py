"""
Medical Imaging Analysis Agent - Graph (Module 5)

Defines the LangGraph workflow that orchestrates the agents.

Flow:
    START → analyze → search_literature → review → [decision]
                                                      ↓
                                          ┌──────────┴──────────┐
                                          ↓          ↓          ↓
                                      finalize   reanalyze    fail
                                          ↓          ↓          ↓
                                         END      review       END
"""

from typing import Optional

from langgraph.graph import StateGraph, END

from agent.state import AgentState
from agent.nodes import (
    analyze_node,
    search_literature_node,
    review_node,
    reanalyze_node,
    finalize_node,
    fail_node,
    should_reanalyze,
)


# =============================================================================
# GRAPH BUILDER
# =============================================================================

def build_analysis_graph() -> StateGraph:
    """
    Build the medical imaging analysis workflow graph.
    
    Returns:
        Compiled StateGraph ready for execution
    """
    # Create graph with AgentState
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("analyze", analyze_node)
    graph.add_node("search_literature", search_literature_node)
    graph.add_node("review", review_node)
    graph.add_node("reanalyze", reanalyze_node)
    graph.add_node("finalize", finalize_node)
    graph.add_node("fail", fail_node)
    
    # Set entry point
    graph.set_entry_point("analyze")
    
    # Add edges (sequential flow)
    graph.add_edge("analyze", "search_literature")
    graph.add_edge("search_literature", "review")
    
    # Conditional edge after review
    graph.add_conditional_edges(
        "review",
        should_reanalyze,
        {
            "finalize": "finalize",
            "reanalyze": "reanalyze",
            "fail": "fail",
        }
    )
    
    # Reanalyze goes back to review
    graph.add_edge("reanalyze", "review")
    
    # Terminal nodes
    graph.add_edge("finalize", END)
    graph.add_edge("fail", END)
    
    return graph.compile()


# =============================================================================
# WORKFLOW EXECUTION
# =============================================================================

# Compiled graph (singleton)
_graph: Optional[StateGraph] = None


def get_graph() -> StateGraph:
    """Get or create the compiled graph."""
    global _graph
    if _graph is None:
        _graph = build_analysis_graph()
    return _graph


async def run_analysis(
    image_base64: str,
    clinical_context=None,
    media_type: str = "image/jpeg",
) -> AgentState:
    """
    Run the full analysis workflow.
    
    Args:
        image_base64: Base64-encoded image data
        clinical_context: Optional ClinicalContext object
        media_type: MIME type of the image
        
    Returns:
        Final AgentState with results or error
    """
    graph = get_graph()
    
    # Initialize state
    initial_state = AgentState(
        image_base64=image_base64,
        clinical_context=clinical_context,
        media_type=media_type,
    )
    
    # Run the graph
    final_state = await graph.ainvoke(initial_state)
    
    return final_state


async def run_analysis_with_streaming(
    image_base64: str,
    clinical_context=None,
    media_type: str = "image/jpeg",
):
    """
    Run the analysis workflow with streaming updates.
    
    Yields AgentState after each node execution for progress tracking.
    
    Args:
        image_base64: Base64-encoded image data
        clinical_context: Optional ClinicalContext object
        media_type: MIME type of the image
        
    Yields:
        AgentState after each step
    """
    graph = get_graph()
    
    # Initialize state
    initial_state = AgentState(
        image_base64=image_base64,
        clinical_context=clinical_context,
        media_type=media_type,
    )
    
    # Stream through the graph
    async for state in graph.astream(initial_state):
        # state is a dict with node name as key
        for node_name, node_state in state.items():
            yield node_state
