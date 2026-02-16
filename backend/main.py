"""
Medical Imaging Analysis Agent - FastAPI Application (Module 6)

Main application entry point.

Run with:
    uvicorn main:app --reload
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routers.analysis import router as analysis_router
from agent.prompts import ANALYSIS_DISCLAIMER


# =============================================================================
# APPLICATION
# =============================================================================

app = FastAPI(
    title="Medical Imaging Analysis Agent",
    description="""
A multi-agent medical imaging analysis system with structured output, 
confidence scoring, literature search, and self-review capabilities.

## Features
- Vision-based medical image analysis (GPT-4o)
- Multi-agent review system for quality assurance
- PubMed literature search for supporting references
- Confidence scoring with reasoning
- Real-time progress streaming via SSE

## Disclaimer
""" + ANALYSIS_DISCLAIMER,
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)


# =============================================================================
# MIDDLEWARE
# =============================================================================

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# =============================================================================
# ROUTERS
# =============================================================================

app.include_router(analysis_router)


# =============================================================================
# ROOT ENDPOINTS
# =============================================================================

@app.get("/")
async def root():
    """Root endpoint with API info."""
    return {
        "name": "Medical Imaging Analysis Agent",
        "version": "1.0.0",
        "docs": "/docs",
        "disclaimer": ANALYSIS_DISCLAIMER,
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
