"""Main application module"""
import os
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import create_engine, event
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import sessionmaker

# Add src to path for imports
sys.path.insert(0, os.path.dirname(__file__))

from config import settings
from models import Base
from utils.logger import get_logger
from utils.errors import PhotoAlbumException
from dependencies import set_async_session
import dependencies

logger = get_logger(__name__)

# Database setup
DATABASE_URL = settings.DATABASE_URL

# Create async engine
engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    future=True,
    connect_args={"timeout": 30, "check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# Create session factory
async_session = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autocommit=False,
    autoflush=False,
)


async def init_db():
    """Initialize database tables"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database initialized")


# Set dependency injection
set_async_session(async_session)


async def close_db():
    """Close database connections"""
    await engine.dispose()
    logger.info("Database closed")


# Get database session from dependencies module
from dependencies import get_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for app startup/shutdown"""
    # Startup
    await init_db()
    logger.info("Application started")
    yield
    # Shutdown
    await close_db()
    logger.info("Application stopped")


# Create FastAPI app
app = FastAPI(
    title=settings.API_TITLE,
    version=settings.API_VERSION,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Error handler
@app.exception_handler(PhotoAlbumException)
async def photo_album_exception_handler(request: Request, exc: PhotoAlbumException):
    """Handle custom PhotoAlbumException"""
    from fastapi.responses import JSONResponse
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "ok", "version": settings.API_VERSION}

# Import after app is created to avoid circular imports
from api.albums import router as albums_router
from api.photos import router as photos_router
import importlib
import_module = importlib.import_module('api.import')
import_router = import_module.router


# Register API routers
app.include_router(albums_router, prefix="/api", tags=["albums"])
app.include_router(photos_router, prefix="/api", tags=["photos"])
app.include_router(import_router, prefix="/api", tags=["import"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="localhost",
        port=8000,
        reload=True,
        log_level=settings.LOG_LEVEL.lower(),
    )
