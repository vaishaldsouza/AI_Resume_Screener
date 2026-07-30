"""
Configuration settings for the AI-Powered Resume Screening System.
"""

import os
from pathlib import Path
from typing import Optional


class Config:
    """Application configuration."""
    
    # Base directory
    BASE_DIR = Path(__file__).parent
    
    # Upload directory
    UPLOAD_DIR = BASE_DIR / "uploads"
    UPLOAD_DIR.mkdir(exist_ok=True)
    
    # Output directory
    OUTPUT_DIR = BASE_DIR / "output"
    OUTPUT_DIR.mkdir(exist_ok=True)
    
    # API Configuration
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", "8000"))
    API_RELOAD = os.getenv("API_RELOAD", "true").lower() == "true"
    
    # LLM Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    
    # Default LLM provider
    DEFAULT_LLM_PROVIDER = "openai"
    
    # Supported file types
    SUPPORTED_RESUME_FORMATS = {".pdf", ".docx", ".txt"}
    
    # Skill keywords (can be extended)
    SKILL_KEYWORDS = [
        "python", "java", "c++", "javascript", "react", "node.js", "sql", "mysql",
        "postgresql", "mongodb", "aws", "azure", "gcp", "docker", "kubernetes",
        "machine learning", "deep learning", "nlp", "computer vision", "pytorch",
        "tensorflow", "scikit-learn", "pandas", "numpy", "flask", "fastapi",
        "django", "git", "github", "html", "css", "rest api", "data analysis",
        "data visualization", "excel", "power bi", "tableau", "linux", "agile",
        "communication", "leadership", "teamwork", "problem solving"
    ]
    
    @classmethod
    def get_llm_api_key(cls, provider: str) -> Optional[str]:
        """Get API key for specified LLM provider."""
        if provider == "openai":
            return cls.OPENAI_API_KEY
        elif provider == "anthropic":
            return cls.ANTHROPIC_API_KEY
        return None


# For backward compatibility with existing code
SKILL_KEYWORDS = Config.SKILL_KEYWORDS
