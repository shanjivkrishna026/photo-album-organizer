import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

from .date_group import Base


class Album(Base):
    """Container for photos grouped by date"""
    __tablename__ = "albums"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    date_group_id = Column(String(36), ForeignKey("date_groups.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    display_order = Column(Integer, nullable=False)
    photo_count = Column(Integer, nullable=False, default=0)
    thumbnail_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    modified_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    date_group = relationship("DateGroup", back_populates="albums")
    photos = relationship("Photo", back_populates="album", cascade="all, delete-orphan")

    # Constraints
    __table_args__ = (
        CheckConstraint('photo_count >= 0', name='ck_photo_count_positive'),
        Index('idx_date_group_id_order', 'date_group_id', 'display_order'),
    )

    def __repr__(self):
        return f"<Album {self.name} ({self.photo_count} photos)>"
