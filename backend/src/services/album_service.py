"""Album service for managing albums"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from models import Album, DateGroup
from utils.logger import get_logger
from utils.errors import AlbumNotFound, InvalidOrder

logger = get_logger(__name__)


class AlbumService:
    """Service for managing albums"""

    @staticmethod
    async def get_or_create_album_for_date(
        session: AsyncSession,
        date_group: DateGroup,
        date: datetime
    ) -> Album:
        """Get or create an album for the given date group"""
        # Format album name
        album_name = date.strftime(f"%B {date.year}")

        # Try to find existing album with this name in group
        result = await session.execute(
            select(Album).where(
                (Album.date_group_id == date_group.id) & 
                (Album.name == album_name)
            )
        )
        album = result.scalar_one_or_none()

        if album:
            logger.info(f"Found existing album: {album_name}")
            return album

        # Create new album
        # Get max display_order in this group
        count_result = await session.execute(
            select(func.count(Album.id)).where(Album.date_group_id == date_group.id)
        )
        next_order = count_result.scalar() + 1

        album = Album(
            date_group_id=date_group.id,
            name=album_name,
            display_order=next_order,
            photo_count=0
        )
        session.add(album)
        await session.flush()

        logger.info(f"Created new album: {album_name}")
        return album

    @staticmethod
    async def increment_photo_count(session: AsyncSession, album_id: str, count: int = 1):
        """Increment the photo count for an album"""
        result = await session.execute(
            select(Album).where(Album.id == album_id)
        )
        album = result.scalar_one_or_none()

        if not album:
            raise AlbumNotFound(album_id)

        album.photo_count += count
        await session.flush()

    @staticmethod
    async def reorder_album(
        session: AsyncSession,
        album_id: str,
        new_display_order: int
    ) -> Album:
        """Reorder an album within its date group"""
        # Get the album
        result = await session.execute(
            select(Album).where(Album.id == album_id)
        )
        album = result.scalar_one_or_none()

        if not album:
            raise AlbumNotFound(album_id)

        # Get count of albums in this group
        count_result = await session.execute(
            select(func.count(Album.id)).where(Album.date_group_id == album.date_group_id)
        )
        total_albums = count_result.scalar()

        # Validate new order
        if new_display_order < 1 or new_display_order > total_albums:
            raise InvalidOrder(
                f"Display order must be between 1 and {total_albums}",
                new_display_order
            )

        # Get old order
        old_order = album.display_order

        if old_order == new_display_order:
            return album

        # Get all albums in group
        albums_result = await session.execute(
            select(Album).where(Album.date_group_id == album.date_group_id)
            .order_by(Album.display_order.asc())
        )
        albums = albums_result.scalars().all()

        # Reorder albums
        if old_order < new_display_order:
            # Moving down
            for a in albums:
                if old_order < a.display_order <= new_display_order:
                    a.display_order -= 1
        else:
            # Moving up
            for a in albums:
                if new_display_order <= a.display_order < old_order:
                    a.display_order += 1

        album.display_order = new_display_order
        album.modified_at = datetime.utcnow()
        await session.flush()

        logger.info(f"Reordered album {album_id} to position {new_display_order}")
        return album

    @staticmethod
    async def get_all_grouped_by_date(session: AsyncSession) -> list:
        """Get all albums grouped by date group"""
        result = await session.execute(
            select(DateGroup).order_by(DateGroup.display_order.asc())
        )
        date_groups = result.scalars().all()

        grouped = []
        for group in date_groups:
            albums_result = await session.execute(
                select(Album).where(Album.date_group_id == group.id)
                .order_by(Album.display_order.asc())
            )
            albums = albums_result.scalars().all()

            if albums:
                grouped.append({
                    'date_group': group,
                    'albums': albums
                })

        return grouped
