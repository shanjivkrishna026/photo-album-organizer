"""DateGroup service for managing temporal groupings"""
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from models import DateGroup
from utils.logger import get_logger

logger = get_logger(__name__)


class DateGroupService:
    """Service for managing date groups"""

    @staticmethod
    async def get_or_create_group_for_date(
        session: AsyncSession,
        date: datetime
    ) -> DateGroup:
        """Get or create a date group for the given date"""
        year = date.year
        month = date.month

        # Try to find existing group
        result = await session.execute(
            select(DateGroup).where(
                (DateGroup.year == year) & (DateGroup.month == month)
            )
        )
        group = result.scalar_one_or_none()

        if group:
            logger.info(f"Found existing date group: {year}-{month:02d}")
            return group

        # Create new group
        group = DateGroup(year=year, month=month, display_order=0)
        session.add(group)
        await session.flush()

        logger.info(f"Created new date group: {year}-{month:02d}")
        return group

    @staticmethod
    async def get_all_groups_with_albums(session: AsyncSession) -> list:
        """Get all date groups ordered by display_order"""
        result = await session.execute(
            select(DateGroup).order_by(DateGroup.display_order.asc())
        )
        return result.scalars().all()

    @staticmethod
    async def recalculate_display_orders(session: AsyncSession):
        """Recalculate display orders for all groups"""
        groups = await session.execute(
            select(DateGroup).order_by(DateGroup.year.desc(), DateGroup.month.desc())
        )
        for idx, group in enumerate(groups.scalars(), 1):
            group.display_order = idx
        await session.flush()
        logger.info("Recalculated date group display orders")
