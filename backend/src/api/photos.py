"""Photo API endpoints"""
from fastapi import APIRouter, Depends, Query
from fastapi.responses import JSONResponse, FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from pathlib import Path

from dependencies import get_db
from services.photo_service import PhotoService
from config import settings
from utils.logger import get_logger
from utils.errors import PhotoNotFound, AlbumNotFound

logger = get_logger(__name__)
router = APIRouter()


@router.get("/albums/{album_id}/photos")
async def get_photos(
    album_id: str,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db)
):
    """Get paginated photos for an album"""
    try:
        photos, total = await PhotoService.get_photos_by_album(db, album_id, limit, offset)

        data = [
            {
                "id": photo.id,
                "album_id": photo.album_id,
                "filename": photo.filename,
                "date_taken": photo.date_taken.isoformat(),
                "thumbnail_path": f"/thumbnails/{photo.id}.jpg",
                "display_order": photo.display_order,
            }
            for photo in photos
        ]

        page = (offset // limit) + 1 if limit > 0 else 1

        return JSONResponse({
            "success": True,
            "data": data,
            "meta": {
                "total": total,
                "limit": limit,
                "offset": offset,
                "page": page,
            }
        })

    except Exception as e:
        logger.error(f"Error fetching photos: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "Failed to retrieve photos",
                    "details": {}
                }
            }
        )


@router.get("/photos/{photo_id}")
async def get_photo_details(
    photo_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Get detailed photo information"""
    try:
        photo = await PhotoService.get_photo_by_id(db, photo_id)

        return JSONResponse({
            "success": True,
            "data": {
                "id": photo.id,
                "album_id": photo.album_id,
                "filename": photo.filename,
                "date_taken": photo.date_taken.isoformat(),
                "date_imported": photo.date_imported.isoformat(),
                "file_size": photo.file_size,
                "thumbnail_path": f"/thumbnails/{photo.id}.jpg",
                "preview_path": f"/previews/{photo.id}_preview.jpg",
                "download_path": f"/photos/{photo.id}.jpg",
                "display_order": photo.display_order,
                "created_at": photo.created_at.isoformat(),
            }
        })

    except PhotoNotFound as e:
        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "error": {
                    "code": e.code,
                    "message": e.message,
                    "details": e.details,
                }
            }
        )
    except Exception as e:
        logger.error(f"Error fetching photo: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "Failed to retrieve photo",
                    "details": {}
                }
            }
        )


@router.delete("/photos/{photo_id}")
async def delete_photo(
    photo_id: str,
    db: AsyncSession = Depends(get_db)
):
    """Delete a photo"""
    try:
        await PhotoService.delete_photo(db, photo_id)
        await db.commit()

        return JSONResponse(
            status_code=204,
            content={}
        )

    except PhotoNotFound as e:
        return JSONResponse(
            status_code=404,
            content={
                "success": False,
                "error": {
                    "code": e.code,
                    "message": e.message,
                    "details": e.details,
                }
            }
        )
    except Exception as e:
        logger.error(f"Error deleting photo: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "Failed to delete photo",
                    "details": {}
                }
            }
        )


@router.get("/thumbnails/{photo_id}.jpg")
async def get_thumbnail(photo_id: str):
    """Serve thumbnail image"""
    thumbnail_path = Path(settings.THUMBNAILS_DIR) / f"{photo_id}.jpg"

    if not thumbnail_path.exists():
        return JSONResponse(
            status_code=404,
            content={"error": "Thumbnail not found"}
        )

    return FileResponse(str(thumbnail_path), media_type="image/jpeg")


@router.get("/previews/{photo_id}_preview.jpg")
async def get_preview(photo_id: str):
    """Serve preview image"""
    preview_path = Path(settings.PREVIEWS_DIR) / f"{photo_id}_preview.jpg"

    if not preview_path.exists():
        return JSONResponse(
            status_code=404,
            content={"error": "Preview not found"}
        )

    return FileResponse(str(preview_path), media_type="image/jpeg")


@router.get("/photos/{photo_id}.jpg")
async def get_photo(photo_id: str, db: AsyncSession = Depends(get_db)):
    """Serve full-resolution photo"""
    try:
        photo = await PhotoService.get_photo_by_id(db, photo_id)
        
        photo_path = Path(photo.file_path)
        if not photo_path.exists():
            return JSONResponse(
                status_code=404,
                content={"error": "Photo not found"}
            )

        return FileResponse(str(photo_path), media_type="image/jpeg")

    except PhotoNotFound:
        return JSONResponse(
            status_code=404,
            content={"error": "Photo not found"}
        )
