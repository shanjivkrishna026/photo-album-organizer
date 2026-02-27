import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint, UniqueConstraint, Index
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.sqlite import VARCHAR

Base = declarative_base()


class DateGroup(Base):
    """Temporal grouping of albums by year/month"""
    __tablename__ = "date_groups"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)
    display_order = Column(Integer, nullable=False, default=1)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    albums = relationship("Album", back_populates="date_group", cascade="all, delete-orphan")

    # Constraints
    __table_args__ = (
        UniqueConstraint('year', 'month', name='uq_year_month'),
        Index('idx_display_order', 'display_order'),
    )

    def __repr__(self):
        return f"<DateGroup {self.year}-{self.month:02d}>"
