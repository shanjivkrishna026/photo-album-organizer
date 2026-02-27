"""Album API endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_db
from services.album_service import AlbumService
from services.date_group_service import DateGroupService
from schemas.album import AlbumReorderRequest, AlbumResponse, DateGroupResponse, AlbumsGroupedResponse
from utils.logger import get_logger
from utils.errors import AlbumNotFound

logger = get_logger(__name__)
router = APIRouter()


@router.get("/albums")
async def get_albums(db: AsyncSession = Depends(get_db)):
    """Get all albums grouped by date"""
    try:
        grouped = await AlbumService.get_all_grouped_by_date(db)

        data = []
        total_albums = 0
        total_photos = 0

        for group_item in grouped:
            date_group = group_item['date_group']
            albums = group_item['albums']

            total_albums += len(albums)
            total_photos += sum(a.photo_count for a in albums)

            album_responses = [
                {
                    "id": album.id,
                    "name": album.name,
                    "display_order": album.display_order,
                    "photo_count": album.photo_count,
                    "thumbnail_path": album.thumbnail_path,
                    "created_at": album.created_at.isoformat(),
                    "modified_at": album.modified_at.isoformat(),
                }
                for album in albums
            ]

            data.append({
                "date_group": {
                    "id": date_group.id,
                    "year": date_group.year,
                    "month": date_group.month,
                    "display_order": date_group.display_order,
                    "created_at": date_group.created_at.isoformat(),
                },
                "albums": album_responses,
            })

        return JSONResponse({
            "success": True,
            "data": data,
            "meta": {
                "total_albums": total_albums,
                "total_photos": total_photos,
            }
        })

    except Exception as e:
        logger.error(f"Error fetching albums: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "Failed to retrieve albums",
                    "details": {}
                }
            }
        )


@router.post("/albums/{album_id}/reorder")
async def reorder_album(
    album_id: str,
    request: AlbumReorderRequest,
    db: AsyncSession = Depends(get_db)
):
    """Reorder an album within its date group"""
    try:
        album = await AlbumService.reorder_album(db, album_id, request.new_display_order)
        await db.commit()

        return JSONResponse({
            "success": True,
            "data": {
                "id": album.id,
                "name": album.name,
                "display_order": album.display_order,
                "photo_count": album.photo_count,
                "thumbnail_path": album.thumbnail_path,
                "created_at": album.created_at.isoformat(),
                "modified_at": album.modified_at.isoformat(),
            }
        })

    except AlbumNotFound as e:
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
        if hasattr(e, 'code'):
            return JSONResponse(
                status_code=e.status_code,
                content={
                    "success": False,
                    "error": {
                        "code": e.code,
                        "message": e.message,
                        "details": e.details,
                    }
                }
            )
        logger.error(f"Error reordering album: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": "DATABASE_ERROR",
                    "message": "Failed to reorder album",
                    "details": {}
                }
            }
        )
