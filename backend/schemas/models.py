"""
Medical Imaging Analysis Agent - Pydantic Schemas

This module defines all data structures for the medical imaging analysis system.
These schemas serve as the contract between:
- Analyzer Agent (produces MedicalAnalysis)
- Reviewer Agent (produces ReviewFeedback)
- FastAPI endpoints (serializes to JSON)
- Frontend (TypeScript types mirror these)

Design Decisions:
- Severity: 3-point scale (mild/moderate/severe)
- Confidence: High >= 0.8, Medium 0.5-0.79, Low < 0.5
- Confidence level computed from score (not separate LLM output)
- All fields required with sensible defaults (strict mode)
- Location: free-form string (human consumer)
- ICD codes: optional (risk of hallucination)
- Clinical context: echoed in output for traceability
- Max recommendations: 3
- Review approval threshold: 0.7
- Max issues/suggestions: 5 each
- Failed review after max iterations: return error
"""

from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, computed_field, field_validator


# =============================================================================
# ENUMS
# =============================================================================

class Severity(str, Enum):
    """Severity level for findings. 3-point scale for LLM consistency."""
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"


class ConfidenceLevel(str, Enum):
    """Confidence level derived from score. Not set by LLM directly."""
    LOW = "low"          # < 0.5
    MEDIUM = "medium"    # 0.5 - 0.79
    HIGH = "high"        # >= 0.8


class AnalysisStep(str, Enum):
    """Progress steps for SSE streaming updates."""
    ANALYZING = "analyzing"
    SEARCHING = "searching"
    REVIEWING = "reviewing"
    REANALYZING = "reanalyzing"
    FINALIZING = "finalizing"
    COMPLETED = "completed"
    FAILED = "failed"


# =============================================================================
# INPUT SCHEMAS
# =============================================================================

class ClinicalContext(BaseModel):
    """
    Patient clinical context provided as input.
    All fields optional - system works with image only if no context provided.
    Echoed in MedicalAnalysis output for traceability.
    """
    age: Optional[int] = Field(
        default=None,
        description="Patient age in years",
        ge=0,
        le=150
    )
    sex: Optional[str] = Field(
        default=None,
        description="Patient sex: male, female, or other"
    )
    symptoms: List[str] = Field(
        default_factory=list,
        description="List of presenting symptoms (e.g., 'productive cough', 'fever')"
    )
    duration: Optional[str] = Field(
        default=None,
        description="Duration of symptoms (e.g., '2 weeks', '3 days')"
    )
    relevant_history: List[str] = Field(
        default_factory=list,
        description="Relevant medical history (e.g., 'smoker', 'diabetic')"
    )
    reason_for_exam: Optional[str] = Field(
        default=None,
        description="Clinical indication for the imaging study"
    )

    @field_validator("sex")
    @classmethod
    def validate_sex(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        v_lower = v.lower()
        if v_lower not in ("male", "female", "other"):
            raise ValueError("Sex must be 'male', 'female', or 'other'")
        return v_lower


# =============================================================================
# CORE ANALYSIS SCHEMAS
# =============================================================================

class Finding(BaseModel):
    """
    Individual observation from the medical image.

    Distinction:
    - evidence: What you literally SEE in the pixels
    - description: Clinical INTERPRETATION of that evidence
    """
    description: str = Field(
        ...,
        description="Clinical interpretation of the finding (e.g., 'Pneumonia in right lower lobe')"
    )
    location: str = Field(
        ...,
        description="Anatomical location in free-form text (e.g., 'right lower lobe', 'L4-L5 disc space')"
    )
    severity: Severity = Field(
        ...,
        description="Severity level: mild, moderate, or severe"
    )
    evidence: str = Field(
        ...,
        description="Specific visual evidence from the image (e.g., 'patchy airspace opacity with air bronchograms')"
    )


class Diagnosis(BaseModel):
    """
    A diagnostic conclusion derived from findings.
    ICD code is optional to avoid hallucination risk.
    """
    condition: str = Field(
        ...,
        description="The diagnosed condition (e.g., 'Community-acquired pneumonia')"
    )
    icd_code: str = Field(
        default="",
        description="ICD-10 code if known with high confidence, otherwise empty string"
    )
    reasoning: str = Field(
        ...,
        description="Explanation of how the findings led to this diagnosis"
    )


class ConfidenceAssessment(BaseModel):
    """
    Confidence assessment with score, reasoning, and limitations.
    The confidence level is COMPUTED from the score, not set by the LLM.

    Thresholds:
    - High: >= 0.8
    - Medium: 0.5 - 0.79
    - Low: < 0.5
    """
    score: float = Field(
        ...,
        description="Confidence score from 0.0 to 1.0",
        ge=0.0,
        le=1.0
    )
    reasoning: str = Field(
        ...,
        description="Explanation of why this confidence level was assigned"
    )
    limitations: List[str] = Field(
        default_factory=list,
        description="Factors limiting certainty (e.g., 'suboptimal image quality', 'no clinical history')"
    )

    @computed_field
    @property
    def level(self) -> ConfidenceLevel:
        """Compute confidence level from score."""
        if self.score >= 0.8:
            return ConfidenceLevel.HIGH
        elif self.score >= 0.5:
            return ConfidenceLevel.MEDIUM
        else:
            return ConfidenceLevel.LOW


class MedicalAnalysis(BaseModel):
    """
    Complete analysis output from the Analyzer Agent.
    This is the main output schema containing all findings and conclusions.
    """
    clinical_context: Optional[ClinicalContext] = Field(
        default=None,
        description="Echoed clinical context for traceability"
    )
    findings: List[Finding] = Field(
        default_factory=list,
        description="List of individual observations from the image"
    )
    primary_diagnosis: Diagnosis = Field(
        ...,
        description="The main diagnostic conclusion"
    )
    differential_diagnoses: List[Diagnosis] = Field(
        default_factory=list,
        description="Alternative diagnostic possibilities"
    )
    confidence: ConfidenceAssessment = Field(
        ...,
        description="Overall confidence in the analysis"
    )
    recommendations: List[str] = Field(
        default_factory=list,
        description="Suggested next steps (max 3)",
        max_length=3
    )
    summary: str = Field(
        ...,
        description="Brief plain-language summary of the analysis"
    )

    @field_validator("recommendations")
    @classmethod
    def validate_recommendations(cls, v: List[str]) -> List[str]:
        if len(v) > 3:
            raise ValueError("Maximum 3 recommendations allowed")
        return v


# =============================================================================
# REVIEW SCHEMAS
# =============================================================================

class ReviewFeedback(BaseModel):
    """
    Output from the Reviewer Agent.

    Approval logic:
    - score >= 0.7: approved
    - score < 0.7: needs reanalysis
    - After max iterations with score < 0.7: system fails with error
    """
    score: float = Field(
        ...,
        description="Quality score from 0.0 to 1.0",
        ge=0.0,
        le=1.0
    )
    issues: List[str] = Field(
        default_factory=list,
        description="Problems found in the analysis (max 5)"
    )
    suggestions: List[str] = Field(
        default_factory=list,
        description="Suggestions for improvement (max 5)"
    )
    missed_findings: List[str] = Field(
        default_factory=list,
        description="Potential findings the analyzer may have overlooked"
    )
    confidence_appropriate: bool = Field(
        ...,
        description="Whether the confidence level is justified given the evidence"
    )
    reasoning: str = Field(
        ...,
        description="Overall assessment explaining the review score"
    )

    @computed_field
    @property
    def approved(self) -> bool:
        """Compute approval status from score. Threshold: 0.7"""
        return self.score >= 0.7

    @field_validator("issues")
    @classmethod
    def validate_issues(cls, v: List[str]) -> List[str]:
        if len(v) > 5:
            raise ValueError("Maximum 5 issues allowed")
        return v

    @field_validator("suggestions")
    @classmethod
    def validate_suggestions(cls, v: List[str]) -> List[str]:
        if len(v) > 5:
            raise ValueError("Maximum 5 suggestions allowed")
        return v


# =============================================================================
# REFERENCE SCHEMAS
# =============================================================================

class Reference(BaseModel):
    """
    A PubMed literature reference.
    Populated by the PubMed search tool.
    """
    pmid: str = Field(
        ...,
        description="PubMed ID (e.g., '34567890')"
    )
    title: str = Field(
        ...,
        description="Article title"
    )
    authors: List[str] = Field(
        default_factory=list,
        description="List of author names"
    )
    abstract: str = Field(
        default="",
        description="Article abstract text"
    )
    url: str = Field(
        ...,
        description="URL to the PubMed page"
    )
    publication_date: str = Field(
        default="",
        description="Publication date"
    )


# =============================================================================
# PROGRESS SCHEMAS
# =============================================================================

class AnalysisProgress(BaseModel):
    """
    SSE streaming update for frontend progress tracking.
    Step is an enum so frontend can build predictable UI.
    """
    step: AnalysisStep = Field(
        ...,
        description="Current step in the analysis workflow"
    )
    status: str = Field(
        ...,
        description="Status: 'started', 'completed', or 'failed'"
    )
    message: str = Field(
        ...,
        description="Human-readable progress message"
    )
    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="When this update occurred"
    )
    data: Optional[dict] = Field(
        default=None,
        description="Optional extra data for this step"
    )

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        if v not in ("started", "completed", "failed"):
            raise ValueError("Status must be 'started', 'completed', or 'failed'")
        return v


# =============================================================================
# CONSTANTS
# =============================================================================

# Confidence thresholds
CONFIDENCE_HIGH_THRESHOLD = 0.8
CONFIDENCE_MEDIUM_THRESHOLD = 0.5

# Review thresholds
REVIEW_APPROVAL_THRESHOLD = 0.7
MAX_REANALYSIS_ITERATIONS = 2

# Limits
MAX_RECOMMENDATIONS = 3
MAX_ISSUES = 5
MAX_SUGGESTIONS = 5
