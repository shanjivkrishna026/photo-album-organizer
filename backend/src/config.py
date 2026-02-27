import os
from pathlib import Path
from pydantic_settings import BaseSettings

# Get base directories
BASE_DIR = Path(__file__).parent.parent
PROJECT_ROOT = BASE_DIR.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
IMAGES_DIR = DATA_DIR / "images"
THUMBNAILS_DIR = DATA_DIR / "thumbnails"
PREVIEWS_DIR = DATA_DIR / "previews"

# Create directories if they don't exist
IMAGES_DIR.mkdir(parents=True, exist_ok=True)
THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)
PREVIEWS_DIR.mkdir(parents=True, exist_ok=True)

# Prepare database URL - use forward slashes for SQLite path
db_path = DATA_DIR / 'photo_albums.db'
# Convert to string and normalize path for SQLite
db_path_str = str(db_path).replace("\\", "/")


class Settings(BaseSettings):
    """Application settings from environment variables"""
    
    # Database
    DATABASE_URL: str = f"sqlite+aiosqlite:///{db_path_str}"
    
    # Paths
    IMAGES_DIR: str = str(IMAGES_DIR)
    THUMBNAILS_DIR: str = str(THUMBNAILS_DIR)
    PREVIEWS_DIR: str = str(PREVIEWS_DIR)
    
    # Image processing
    THUMBNAIL_SIZE: tuple = (200, 200)
    PREVIEW_SIZE: tuple = (800, 600)
    MAX_FILE_SIZE: int = 100 * 1024 * 1024  # 100MB
    MAX_FILES_PER_REQUEST: int = 100
    SUPPORTED_FORMATS: set = {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP'}
    
    # API
    API_TITLE: str = "Photo Album API"
    API_VERSION: str = "1.0.0"
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000"]
    
    # Logging
    LOG_LEVEL: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
