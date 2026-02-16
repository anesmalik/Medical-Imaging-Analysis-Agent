"""
Medical Imaging Analysis Agent - Analyzer (Module 3)

The primary analysis agent that interprets medical images and produces
structured MedicalAnalysis output using GPT-4o with vision.

Design Decisions:
- Model: GPT-4o (stronger vision + reasoning for medical context)
- Temperature: 0.1 (slight variation, mostly consistent)
- Max tokens: 4096 (room for detailed multi-finding analyses)
- Structured output via LangChain's with_structured_output()
- Guardrails in system prompt (no examples needed)
"""

import base64
from pathlib import Path
from typing import Optional

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI

from config import (
    OPENAI_API_KEY,
    ANALYZER_MODEL,
    ANALYZER_TEMPERATURE,
    ANALYZER_MAX_TOKENS,
    get_langfuse_handler,
)
from schemas.models import ClinicalContext, MedicalAnalysis
from agent.prompts import (
    ANALYZER_SYSTEM_PROMPT,
    ANALYZER_USER_PROMPT_WITH_CONTEXT,
    ANALYZER_USER_PROMPT_NO_CONTEXT,
)


# =============================================================================
# ANALYZER AGENT
# =============================================================================

class AnalyzerAgent:
    """
    Medical image analyzer using GPT-4o-mini with vision.
    
    Produces structured MedicalAnalysis output from medical images.
    """
    
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the analyzer agent.
        
        Args:
            api_key: OpenAI API key. If None, uses config/env var.
        """
        # Get Langfuse handler if enabled
        callbacks = []
        langfuse_handler = get_langfuse_handler()
        if langfuse_handler:
            callbacks.append(langfuse_handler)
        
        self.llm = ChatOpenAI(
            model=ANALYZER_MODEL,
            temperature=ANALYZER_TEMPERATURE,
            max_tokens=ANALYZER_MAX_TOKENS,
            api_key=api_key or OPENAI_API_KEY,
            callbacks=callbacks if callbacks else None,
        )
        
        # Bind structured output to force schema compliance
        self.structured_llm = self.llm.with_structured_output(MedicalAnalysis)
    
    def _build_user_prompt(self, clinical_context: Optional[ClinicalContext]) -> str:
        """
        Build the user prompt based on available clinical context.
        
        Args:
            clinical_context: Optional patient clinical information
            
        Returns:
            Formatted user prompt string
        """
        if clinical_context is None:
            return ANALYZER_USER_PROMPT_NO_CONTEXT
        
        # Format symptoms and history as comma-separated strings
        symptoms = ", ".join(clinical_context.symptoms) if clinical_context.symptoms else "Not provided"
        relevant_history = ", ".join(clinical_context.relevant_history) if clinical_context.relevant_history else "Not provided"
        
        return ANALYZER_USER_PROMPT_WITH_CONTEXT.format(
            age=clinical_context.age or "Not provided",
            sex=clinical_context.sex or "Not provided",
            symptoms=symptoms,
            duration=clinical_context.duration or "Not provided",
            relevant_history=relevant_history,
            reason_for_exam=clinical_context.reason_for_exam or "Not provided",
        )
    
    def _build_image_content(self, image_base64: str, media_type: str = "image/jpeg") -> dict:
        """
        Build the image content block for the multimodal message.
        
        Args:
            image_base64: Base64-encoded image data
            media_type: MIME type of the image (default: image/jpeg)
            
        Returns:
            Image content dict for LangChain message
        """
        return {
            "type": "image_url",
            "image_url": {
                "url": f"data:{media_type};base64,{image_base64}",
                "detail": "high",  # Use high detail for medical images
            },
        }
    
    def _build_messages(
        self,
        image_base64: str,
        clinical_context: Optional[ClinicalContext] = None,
        media_type: str = "image/jpeg",
    ) -> list:
        """
        Build the complete message list for the LLM.
        
        Args:
            image_base64: Base64-encoded image data
            clinical_context: Optional patient clinical information
            media_type: MIME type of the image
            
        Returns:
            List of messages for the LLM
        """
        system_message = SystemMessage(content=ANALYZER_SYSTEM_PROMPT)
        
        user_prompt = self._build_user_prompt(clinical_context)
        
        # Multimodal message with text and image
        human_message = HumanMessage(
            content=[
                {"type": "text", "text": user_prompt},
                self._build_image_content(image_base64, media_type),
            ]
        )
        
        return [system_message, human_message]
    
    async def analyze(
        self,
        image_base64: str,
        clinical_context: Optional[ClinicalContext] = None,
        media_type: str = "image/jpeg",
    ) -> MedicalAnalysis:
        """
        Analyze a medical image and return structured analysis.
        
        Args:
            image_base64: Base64-encoded image data
            clinical_context: Optional patient clinical information
            media_type: MIME type of the image (default: image/jpeg)
            
        Returns:
            MedicalAnalysis object with findings, diagnosis, confidence, etc.
            
        Raises:
            ValueError: If image data is invalid
            Exception: If LLM call fails
        """
        if not image_base64:
            raise ValueError("Image data is required")
        
        messages = self._build_messages(image_base64, clinical_context, media_type)
        
        # Call LLM with structured output
        analysis = await self.structured_llm.ainvoke(messages)
        
        # Echo clinical context in output for traceability
        if clinical_context is not None:
            analysis.clinical_context = clinical_context
        
        return analysis
    
    def analyze_sync(
        self,
        image_base64: str,
        clinical_context: Optional[ClinicalContext] = None,
        media_type: str = "image/jpeg",
    ) -> MedicalAnalysis:
        """
        Synchronous version of analyze.
        
        Args:
            image_base64: Base64-encoded image data
            clinical_context: Optional patient clinical information
            media_type: MIME type of the image
            
        Returns:
            MedicalAnalysis object
        """
        if not image_base64:
            raise ValueError("Image data is required")
        
        messages = self._build_messages(image_base64, clinical_context, media_type)
        
        analysis = self.structured_llm.invoke(messages)
        
        if clinical_context is not None:
            analysis.clinical_context = clinical_context
        
        return analysis


# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def load_image_as_base64(image_path: str | Path) -> str:
    """
    Load an image file and return base64-encoded string.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Base64-encoded image data
        
    Raises:
        FileNotFoundError: If image file doesn't exist
    """
    path = Path(image_path)
    if not path.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")
    
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode("utf-8")


def get_media_type(image_path: str | Path) -> str:
    """
    Determine the MIME type from file extension.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        MIME type string
    """
    path = Path(image_path)
    extension = path.suffix.lower()
    
    mime_types = {
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".png": "image/png",
        ".gif": "image/gif",
        ".webp": "image/webp",
    }
    
    return mime_types.get(extension, "image/jpeg")


# =============================================================================
# CONVENIENCE FUNCTION
# =============================================================================

async def analyze_image(
    image_source: str | Path,
    clinical_context: Optional[ClinicalContext] = None,
    api_key: Optional[str] = None,
) -> MedicalAnalysis:
    """
    Convenience function to analyze an image file.
    
    Args:
        image_source: Path to image file OR base64-encoded image data
        clinical_context: Optional patient clinical information
        api_key: OpenAI API key (optional, uses env var if not provided)
        
    Returns:
        MedicalAnalysis object
    """
    agent = AnalyzerAgent(api_key=api_key)
    
    # Check if source is a file path or base64 data
    if isinstance(image_source, Path) or (isinstance(image_source, str) and not image_source.startswith("/")):
        try:
            path = Path(image_source)
            if path.exists():
                image_base64 = load_image_as_base64(path)
                media_type = get_media_type(path)
                return await agent.analyze(image_base64, clinical_context, media_type)
        except Exception:
            pass
    
    # Assume it's base64 data
    return await agent.analyze(str(image_source), clinical_context)
