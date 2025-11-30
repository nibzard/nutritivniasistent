import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    # API Keys
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    
    # Model Configuration
    DETECTION_MODEL: str = os.getenv("DETECTION_MODEL", "gemini-2.0-flash")
    NUTRITION_MODEL: str = os.getenv("NUTRITION_MODEL", "gemini-2.5-pro-preview-06-05")
    
    # Feature Flags
    ENABLE_IMAGE_ANALYSIS: bool = os.getenv("ENABLE_IMAGE_ANALYSIS", "true").lower() == "true"
    ENABLE_MANUAL_ENTRY: bool = os.getenv("ENABLE_MANUAL_ENTRY", "true").lower() == "true"
    ENABLE_MEAL_DELETION: bool = os.getenv("ENABLE_MEAL_DELETION", "true").lower() == "true"
    
    # Database Configuration
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "nutrition.db")
    
    # App Settings
    DEFAULT_DATE_RANGE_DAYS: int = int(os.getenv("DEFAULT_DATE_RANGE_DAYS", "7"))
    MAX_UPLOAD_SIZE_MB: int = int(os.getenv("MAX_UPLOAD_SIZE_MB", "10"))


config = Config()
