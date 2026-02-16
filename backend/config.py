"""
Medical Imaging Analysis Agent - Configuration

Loads environment variables and provides centralized config.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# Load .env file from backend directory
env_path = Path(__file__).parent / ".env"
load_dotenv(env_path)


# =============================================================================
# API KEYS
# =============================================================================

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise ValueError(
        "OPENAI_API_KEY environment variable is required. "
        "Copy .env.example to .env and add your API key."
    )


# =============================================================================
# MODEL CONFIGURATION
# =============================================================================

# Analyzer uses GPT-4o for stronger vision + reasoning
ANALYZER_MODEL = os.getenv("ANALYZER_MODEL", "gpt-4o")

# Reviewer uses GPT-4o-mini (only checks text, cost-effective)
REVIEWER_MODEL = os.getenv("REVIEWER_MODEL", "gpt-4o-mini")

# Temperature settings
ANALYZER_TEMPERATURE = 0.1
REVIEWER_TEMPERATURE = 0.1

# Max tokens
ANALYZER_MAX_TOKENS = 4096
REVIEWER_MAX_TOKENS = 2048


# =============================================================================
# PUBMED CONFIGURATION
# =============================================================================

PUBMED_MAX_RESULTS = 5
PUBMED_YEARS_BACK = 10


# =============================================================================
# WORKFLOW CONFIGURATION
# =============================================================================

# Review threshold - score >= this means approved
REVIEW_APPROVAL_THRESHOLD = 0.7

# Max reanalysis attempts before failing
MAX_REANALYSIS_ITERATIONS = 2


# =============================================================================
# LANGFUSE CONFIGURATION (Optional)
# =============================================================================

LANGFUSE_ENABLED = os.getenv("LANGFUSE_ENABLED", "false").lower() == "true"
LANGFUSE_PUBLIC_KEY = os.getenv("LANGFUSE_PUBLIC_KEY", "")
LANGFUSE_SECRET_KEY = os.getenv("LANGFUSE_SECRET_KEY", "")
LANGFUSE_HOST = os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")


def get_langfuse_handler():
    """
    Get Langfuse callback handler if enabled.
    
    Returns:
        CallbackHandler or None if Langfuse is disabled
    """
    if not LANGFUSE_ENABLED:
        return None
    
    if not LANGFUSE_PUBLIC_KEY or not LANGFUSE_SECRET_KEY:
        print("Warning: LANGFUSE_ENABLED=true but keys not set. Disabling Langfuse.")
        return None
    
    try:
        from langfuse.callback import CallbackHandler
        return CallbackHandler(
            public_key=LANGFUSE_PUBLIC_KEY,
            secret_key=LANGFUSE_SECRET_KEY,
            host=LANGFUSE_HOST,
        )
    except ImportError:
        print("Warning: langfuse not installed. Run: pip install langfuse")
        return None
