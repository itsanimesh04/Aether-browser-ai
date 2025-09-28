"""Configuration settings for the Web Navigator AI Agent."""
from pathlib import Path
from typing import Literal
from pydantic_settings import BaseSettings, SettingsConfigDict
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

class Settings(BaseSettings):
    """Application settings loaded from environment variables using Pydantic v2."""

    # API Configuration
    APP_NAME: str = "Web Navigator AI Agent"
    VERSION: str = "1.0.0"
    DEBUG: bool = False  # will read "true"/"false" properly

    # LLM Configuration
    LLM_MODE: Literal["ollama", "gemini", "mock"] = "ollama"
    GEMINI_API_KEY: str = ""  # optional
    LOCAL_LLM_URL: str = "http://localhost:11434"
    LOCAL_LLM_MODEL: str = "tinyllama"

    # Browser Configuration
    HEADLESS: bool = False
    BROWSER_TIMEOUT: int = 30000

    # Database
    DATABASE_PATH: str = "./data/tasks.db"

    # Server Configuration
    PORT: int = 8000
    HOST: str = "0.0.0.0"

    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "./logs/app.log"

    # Pydantic v2 config
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

# Instantiate settings
settings = Settings()

# Ensure required directories exist
Path("./data").mkdir(exist_ok=True)
Path("./logs").mkdir(exist_ok=True)

# Debug info
print(f"[CONFIG] App: {settings.APP_NAME} v{settings.VERSION}")
print(f"[CONFIG] LLM Mode: {settings.LLM_MODE} (Model: {settings.LOCAL_LLM_MODEL})")
print(f"[CONFIG] Headless: {settings.HEADLESS} | Browser Timeout: {settings.BROWSER_TIMEOUT}ms")
print(f"[CONFIG] Database: {settings.DATABASE_PATH}")
