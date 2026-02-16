"""
Medical Imaging Analysis Agent - Reviewer (Module 4)

The reviewer agent that critiques the analyzer's work and decides
if reanalysis is needed. Uses GPT-4o-mini (text only, no vision).

Design Decisions:
- Model: GPT-4o-mini (only reviews text, cost-effective)
- Input: Analysis text only (no image)
- Output: ReviewFeedback with score and issues
- Approval threshold: 0.7 (set in config)
"""

from typing import Optional

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from config import (
    OPENAI_API_KEY,
    REVIEWER_MODEL,
    REVIEWER_TEMPERATURE,
    REVIEWER_MAX_TOKENS,
    get_langfuse_handler,
)
from schemas.models import MedicalAnalysis, ReviewFeedback
from agent.prompts import REVIEWER_SYSTEM_PROMPT, REVIEWER_USER_PROMPT


# =============================================================================
# REVIEWER AGENT
# =============================================================================

class ReviewerAgent:
    """
    Medical analysis reviewer using GPT-4o-mini.
    
    Reviews MedicalAnalysis output and produces ReviewFeedback.
    Does not see the original image—only critiques the analysis text.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the reviewer agent.
        
        Args:
            api_key: OpenAI API key. If None, uses config/env var.
        """
        # Get Langfuse handler if enabled
        callbacks = []
        langfuse_handler = get_langfuse_handler()
        if langfuse_handler:
            callbacks.append(langfuse_handler)
        
        self.llm = ChatOpenAI(
            model=REVIEWER_MODEL,
            temperature=REVIEWER_TEMPERATURE,
            max_tokens=REVIEWER_MAX_TOKENS,
            api_key=api_key or OPENAI_API_KEY,
            callbacks=callbacks if callbacks else None,
        )
        
        # Bind structured output to force schema compliance
        self.structured_llm = self.llm.with_structured_output(ReviewFeedback)
    
    def _format_clinical_context(self, analysis: MedicalAnalysis) -> str:
        """Format clinical context for the review prompt."""
        if analysis.clinical_context is None:
            return "No clinical context provided."
        
        ctx = analysis.clinical_context
        parts = []
        
        if ctx.age:
            parts.append(f"Age: {ctx.age}")
        if ctx.sex:
            parts.append(f"Sex: {ctx.sex}")
        if ctx.symptoms:
            parts.append(f"Symptoms: {', '.join(ctx.symptoms)}")
        if ctx.duration:
            parts.append(f"Duration: {ctx.duration}")
        if ctx.relevant_history:
            parts.append(f"History: {', '.join(ctx.relevant_history)}")
        if ctx.reason_for_exam:
            parts.append(f"Reason for exam: {ctx.reason_for_exam}")
        
        return "\n".join(parts) if parts else "No clinical context provided."
    
    def _format_findings(self, analysis: MedicalAnalysis) -> str:
        """Format findings for the review prompt."""
        if not analysis.findings:
            return "No findings reported."
        
        parts = []
        for i, finding in enumerate(analysis.findings, 1):
            parts.append(
                f"{i}. {finding.description}\n"
                f"   - Location: {finding.location}\n"
                f"   - Severity: {finding.severity.value}\n"
                f"   - Evidence: {finding.evidence}"
            )
        
        return "\n\n".join(parts)
    
    def _format_diagnosis(self, diagnosis) -> str:
        """Format a diagnosis for the review prompt."""
        parts = [f"Condition: {diagnosis.condition}"]
        if diagnosis.icd_code:
            parts.append(f"ICD Code: {diagnosis.icd_code}")
        parts.append(f"Reasoning: {diagnosis.reasoning}")
        return "\n".join(parts)
    
    def _format_differential_diagnoses(self, analysis: MedicalAnalysis) -> str:
        """Format differential diagnoses for the review prompt."""
        if not analysis.differential_diagnoses:
            return "No differential diagnoses provided."
        
        parts = []
        for i, dx in enumerate(analysis.differential_diagnoses, 1):
            parts.append(f"{i}. {self._format_diagnosis(dx)}")
        
        return "\n\n".join(parts)
    
    def _build_user_prompt(self, analysis: MedicalAnalysis) -> str:
        """
        Build the user prompt from the analysis.
        
        Args:
            analysis: The MedicalAnalysis to review
            
        Returns:
            Formatted user prompt string
        """
        return REVIEWER_USER_PROMPT.format(
            clinical_context=self._format_clinical_context(analysis),
            findings=self._format_findings(analysis),
            primary_diagnosis=self._format_diagnosis(analysis.primary_diagnosis),
            differential_diagnoses=self._format_differential_diagnoses(analysis),
            confidence_score=analysis.confidence.score,
            confidence_level=analysis.confidence.level.value,
            confidence_reasoning=analysis.confidence.reasoning,
            limitations=", ".join(analysis.confidence.limitations) if analysis.confidence.limitations else "None stated",
            recommendations="\n".join(f"- {r}" for r in analysis.recommendations) if analysis.recommendations else "None provided",
            summary=analysis.summary,
        )
    
    def _build_messages(self, analysis: MedicalAnalysis) -> list:
        """
        Build the complete message list for the LLM.
        
        Args:
            analysis: The MedicalAnalysis to review
            
        Returns:
            List of messages for the LLM
        """
        system_message = SystemMessage(content=REVIEWER_SYSTEM_PROMPT)
        user_prompt = self._build_user_prompt(analysis)
        human_message = HumanMessage(content=user_prompt)
        
        return [system_message, human_message]
    
    async def review(self, analysis: MedicalAnalysis) -> ReviewFeedback:
        """
        Review a medical analysis and return feedback.
        
        Args:
            analysis: The MedicalAnalysis to review
            
        Returns:
            ReviewFeedback with score, issues, suggestions, etc.
            
        Raises:
            Exception: If LLM call fails
        """
        messages = self._build_messages(analysis)
        
        # Call LLM with structured output
        feedback = await self.structured_llm.ainvoke(messages)
        
        return feedback
    
    def review_sync(self, analysis: MedicalAnalysis) -> ReviewFeedback:
        """
        Synchronous version of review.
        
        Args:
            analysis: The MedicalAnalysis to review
            
        Returns:
            ReviewFeedback object
        """
        messages = self._build_messages(analysis)
        
        feedback = self.structured_llm.invoke(messages)
        
        return feedback


# =============================================================================
# CONVENIENCE FUNCTION
# =============================================================================

async def review_analysis(
    analysis: MedicalAnalysis,
    api_key: Optional[str] = None,
) -> ReviewFeedback:
    """
    Convenience function to review an analysis.
    
    Args:
        analysis: The MedicalAnalysis to review
        api_key: OpenAI API key (optional, uses env var if not provided)
        
    Returns:
        ReviewFeedback object
    """
    reviewer = ReviewerAgent(api_key=api_key)
    return await reviewer.review(analysis)
