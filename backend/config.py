"""Configuration module for LBS Career Agent backend."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration from environment variables."""

    # Anthropic API
    ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/lbs_career_agent")
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "10"))

    # Backend server
    BACKEND_HOST: str = os.getenv("BACKEND_HOST", "127.0.0.1")
    BACKEND_PORT: int = int(os.getenv("BACKEND_PORT", "9403"))
    BACKEND_URL: str = os.getenv("BACKEND_URL", f"http://{BACKEND_HOST}:{BACKEND_PORT}")

    # Frontend
    FRONTEND_HOST: str = os.getenv("FRONTEND_HOST", "127.0.0.1")
    FRONTEND_PORT: int = int(os.getenv("FRONTEND_PORT", "5175"))

    # Models
    ORCHESTRATOR_MODEL: str = os.getenv("ORCHESTRATOR_MODEL", "claude-sonnet-4-5-20250929")
    DEFAULT_SUBAGENT_MODEL: str = os.getenv("DEFAULT_SUBAGENT_MODEL", "claude-sonnet-4-5-20250929")
    FAST_MODEL: str = os.getenv("FAST_MODEL", "claude-3-5-haiku-20241022")

    # Orchestrator
    ORCHESTRATOR_SYSTEM_PROMPT_PATH: str = os.getenv(
        "ORCHESTRATOR_SYSTEM_PROMPT_PATH",
        "./backend/prompts/orchestrator-system.md"
    )
    WORKING_DIR: str = os.getenv("WORKING_DIR", str(Path.cwd()))

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_DIR: str = os.getenv("LOG_DIR", "./backend/logs")

    @classmethod
    def validate(cls) -> list[str]:
        """Validate required configuration. Returns list of missing/invalid items."""
        errors = []

        if not cls.ANTHROPIC_API_KEY:
            errors.append("ANTHROPIC_API_KEY is required")

        if not cls.DATABASE_URL:
            errors.append("DATABASE_URL is required")

        return errors


# Create global config instance
config = Config()
