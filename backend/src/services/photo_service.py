"""Photo service for managing photos"""
import os
import shutil
from datetime import datetime
from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models import Photo
from config import settings
from utils.logger import get_logger
from utils.errors import PhotoNotFound

logger = get_logger(__name__)


class PhotoService:
    """Service for managing photos"""

    @staticmethod
    async def create_photo(
        session: AsyncSession,
        album_id: str,
        filename: str,
        file_path: str,
        date_taken: datetime,
        thumbnail_path: str,
        file_size: int
    ) -> Photo:
        """Create a new photo record"""
        # Get next display order in album
        result = await session.execute(
            select(Photo).where(Photo.album_id == album_id)
            .order_by(Photo.display_order.desc())
        )
        last_photo = result.scalar_one_or_none()
        next_order = (last_photo.display_order if last_photo else 0) + 1

        photo = Photo(
            album_id=album_id,
            filename=filename,
            file_path=file_path,
            date_taken=date_taken,
            date_imported=datetime.utcnow(),
            file_size=file_size,
            thumbnail_path=thumbnail_path,
            display_order=next_order
        )
        session.add(photo)
        await session.flush()

        logger.info(f"Created photo record: {filename} ({file_size} bytes)")
        return photo

    @staticmethod
    async def get_photos_by_album(
        session: AsyncSession,
        album_id: str,
        limit: int = 50,
        offset: int = 0
    ) -> tuple:
        """Get paginated photos for an album"""
        # Get total count
        count_result = await session.execute(
            select(Photo).where(Photo.album_id == album_id)
        )
        total = len(count_result.scalars().all())

        # Get paginated results
        result = await session.execute(
            select(Photo).where(Photo.album_id == album_id)
            .order_by(Photo.display_order.asc())
            .limit(limit)
            .offset(offset)
        )
        photos = result.scalars().all()

        return photos, total

    @staticmethod
    async def get_photo_by_id(session: AsyncSession, photo_id: str) -> Photo:
        """Get a photo by ID"""
        result = await session.execute(
            select(Photo).where(Photo.id == photo_id)
        )
        photo = result.scalar_one_or_none()

        if not photo:
            raise PhotoNotFound(photo_id)

        return photo

    @staticmethod
    async def delete_photo(session: AsyncSession, photo_id: str):
        """Delete a photo and its files"""
        photo = await PhotoService.get_photo_by_id(session, photo_id)

        # Delete files
        if os.path.exists(photo.file_path):
            os.remove(photo.file_path)
            logger.info(f"Deleted photo file: {photo.file_path}")

        if os.path.exists(photo.thumbnail_path):
            os.remove(photo.thumbnail_path)
            logger.info(f"Deleted thumbnail: {photo.thumbnail_path}")

        # Delete database record
        await session.delete(photo)
        await session.flush()

        logger.info(f"Deleted photo record: {photo_id}")

    @staticmethod
    def move_file_to_storage(file_path: str, photo_id: str) -> str:
        """Move imported file to permanent storage"""
        destination = Path(settings.IMAGES_DIR) / f"{photo_id}.jpg"
        shutil.move(file_path, str(destination))
        logger.info(f"Moved photo to storage: {destination}")
        return str(destination)
