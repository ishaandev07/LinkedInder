"""
ML package for JobTinder.

Note: ML imports are lazy-loaded to avoid issues with Python 3.14 compatibility.
"""
from backend.ml.utils import (
    normalize_skill,
    extract_skills_from_text,
    calculate_company_prestige,
    determine_seniority,
    calculate_skill_match_score,
    COMPANY_PRESTIGE,
    SKILL_MAPPING,
    SOFT_SKILLS
)

# Lazy imports for ML modules that have spaCy dependency
def get_parser():
    """Lazy load parser to avoid spaCy import issues."""
    try:
        from backend.ml.parser import get_parser as _get_parser
        return _get_parser()
    except ImportError as e:
        import logging
        logging.warning(f"ML parser not available: {e}")
        return None

def get_embedder():
    """Lazy load embedder to avoid dependency issues."""
    try:
        from backend.ml.embedder import get_embedder as _get_embedder
        return _get_embedder()
    except ImportError as e:
        import logging
        logging.warning(f"ML embedder not available: {e}")
        return None

def get_scorer():
    """Lazy load scorer."""
    try:
        from backend.ml.matcher import get_scorer as _get_scorer
        return _get_scorer()
    except ImportError as e:
        import logging
        logging.warning(f"ML scorer not available: {e}")
        return None

__all__ = [
    # Utils
    "normalize_skill",
    "extract_skills_from_text",
    "calculate_company_prestige",
    "determine_seniority",
    "calculate_skill_match_score",
    "COMPANY_PRESTIGE",
    "SKILL_MAPPING",
    "SOFT_SKILLS",
    # Lazy loaders
    "get_parser",
    "get_embedder",
    "get_scorer",
]
