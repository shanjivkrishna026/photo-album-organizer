"""Import API endpoints"""
import os
import tempfile
from fastapi import APIRouter, UploadFile, File, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from dependencies import get_db
from config import settings
from services.image_processor import ImageProcessor
from services.date_group_service import DateGroupService
from services.album_service import AlbumService
from services.photo_service import PhotoService
from schemas.photo import ImportResultItem
from utils.logger import get_logger
from utils.errors import (
    NoFiles, FileTooLarge, TooManyFiles, UnsupportedFormat,
    ImportError
)

logger = get_logger(__name__)
router = APIRouter()


@router.post("/import")
async def import_photos(
    files: list[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db)
):
    """Import photos with EXIF extraction and album auto-creation"""
    
    try:
        # Validate inputs
        if not files:
            raise NoFiles()

        if len(files) > settings.MAX_FILES_PER_REQUEST:
            raise TooManyFiles(len(files), settings.MAX_FILES_PER_REQUEST)

        results = []
        imported_count = 0
        failed_count = 0
        total_imported_bytes = 0

        for file in files:
            result_item = {
                "filename": file.filename,
                "status": "success",
            }

            try:
                # Read file into temporary location
                with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp_file:
                    contents = await file.read()
                    tmp_file.write(contents)
                    tmp_path = tmp_file.name
                    file_size = len(contents)

                try:
                    # Validate image
                    is_valid, error_msg, img_format = ImageProcessor.validate_image(
                        tmp_path, file.filename
                    )

                    if not is_valid:
                        if error_msg and "format" in error_msg.lower():
                            raise UnsupportedFormat(file.filename, img_format or "unknown")
                        elif error_msg and "exceeds" in error_msg.lower():
                            raise FileTooLarge(file.filename, file_size, settings.MAX_FILE_SIZE)
                        else:
                            raise UnsupportedFormat(file.filename, img_format or "unknown")

                    # Extract EXIF date
                    date_taken = ImageProcessor.extract_exif_date(tmp_path)

                    # Get or create date group
                    date_group = await DateGroupService.get_or_create_group_for_date(db, date_taken)

                    # Get or create album
                    album = await AlbumService.get_or_create_album_for_date(db, date_group, date_taken)

                    # Create Photo record (with temporary ID for thumbnail)
                    import uuid
                    photo_id = str(uuid.uuid4())

                    # Generate thumbnail
                    thumbnail_path = ImageProcessor.generate_thumbnail(tmp_path, photo_id)

                    # Move file to permanent storage
                    final_path = PhotoService.move_file_to_storage(tmp_path, photo_id)

                    # Create photo record
                    photo = await PhotoService.create_photo(
                        db,
                        album_id=album.id,
                        filename=file.filename,
                        file_path=final_path,
                        date_taken=date_taken,
                        thumbnail_path=thumbnail_path,
                        file_size=file_size
                    )

                    # Increment album photo count
                    await AlbumService.increment_photo_count(db, album.id)

                    # Update result
                    result_item["status"] = "success"
                    result_item["photo_id"] = photo.id
                    result_item["album_id"] = album.id
                    result_item["date_taken"] = date_taken.isoformat()
                    result_item["file_size"] = file_size

                    imported_count += 1
                    total_imported_bytes += file_size

                    logger.info(f"Imported photo: {file.filename} -> {album.name}")

                except Exception as e:
                    result_item["status"] = "error"
                    if hasattr(e, 'code'):
                        result_item["error_code"] = e.code
                        result_item["error_message"] = e.message
                    else:
                        result_item["error_code"] = "IMPORT_ERROR"
                        result_item["error_message"] = str(e)
                    
                    failed_count += 1
                    logger.error(f"Failed to import {file.filename}: {str(e)}")

                finally:
                    # Clean up temp file
                    if os.path.exists(tmp_path):
                        os.remove(tmp_path)

            except Exception as e:
                result_item["status"] = "error"
                result_item["error_code"] = "FILE_ERROR"
                result_item["error_message"] = str(e)
                failed_count += 1
                logger.error(f"File processing error for {file.filename}: {str(e)}")

            results.append(result_item)

        # Commit transaction
        await db.commit()

        return JSONResponse({
            "success": True,
            "data": {
                "imported": imported_count,
                "failed": failed_count,
                "total": len(files),
                "results": results
            },
            "meta": {
                "total_imported_bytes": total_imported_bytes,
                "processing_time_ms": 0  # Would track actual time in production
            }
        })

    except (NoFiles, FileTooLarge, TooManyFiles, UnsupportedFormat, ImportError) as e:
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
    except Exception as e:
        logger.error(f"Unexpected import error: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={
                "success": False,
                "error": {
                    "code": "IMPORT_ERROR",
                    "message": "Unexpected error during import",
                    "details": {}
                }
            }
        )
