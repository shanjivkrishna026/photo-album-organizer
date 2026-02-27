from datetime import datetime
from pydantic import BaseModel, Field
from typing import Optional, List


class DateGroupResponse(BaseModel):
    """DateGroup response schema"""
    id: str
    year: int
    month: int
    display_order: int
    created_at: datetime

    class Config:
        from_attributes = True


class AlbumResponse(BaseModel):
    """Album response schema"""
    id: str
    name: str
    display_order: int
    photo_count: int
    thumbnail_path: Optional[str] = None
    created_at: datetime
    modified_at: datetime

    class Config:
        from_attributes = True


class AlbumDetailResponse(BaseModel):
    """Album detail response with date group"""
    id: str
    date_group_id: str
    name: str
    display_order: int
    photo_count: int
    thumbnail_path: Optional[str] = None
    created_at: datetime
    modified_at: datetime

    class Config:
        from_attributes = True


class AlbumReorderRequest(BaseModel):
    """Request to reorder album"""
    new_display_order: int = Field(..., gt=0, description="New position within date group (1-based)")


class AlbumsGroupedResponse(BaseModel):
    """Albums grouped by date"""
    date_group: DateGroupResponse
    albums: List[AlbumResponse]
