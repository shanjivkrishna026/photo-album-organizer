from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List


class PhotoResponse(BaseModel):
    """Photo response schema for list/grid"""
    id: str
    album_id: str
    filename: str
    date_taken: datetime
    thumbnail_path: str
    display_order: int

    class Config:
        from_attributes = True


class PhotoDetailResponse(BaseModel):
    """Photo detail response for lightbox"""
    id: str
    album_id: str
    filename: str
    date_taken: datetime
    date_imported: datetime
    file_size: int
    thumbnail_path: str
    preview_path: str
    download_path: str
    display_order: int
    created_at: datetime

    class Config:
        from_attributes = True


class ImportResultItem(BaseModel):
    """Result item for import operation"""
    filename: str
    status: str  # "success" or "error"
    photo_id: Optional[str] = None
    album_id: Optional[str] = None
    date_taken: Optional[datetime] = None
    file_size: Optional[int] = None
    error_code: Optional[str] = None
    error_message: Optional[str] = None


class ImportResponse(BaseModel):
    """Response for import endpoint"""
    success: bool
    data: Optional[dict] = None
    error: Optional[dict] = None

    class Config:
        from_attributes = True


class PhotoPagination(BaseModel):
    """Pagination metadata for photos"""
    total: int
    limit: int
    offset: int
    page: int
