import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, CheckConstraint, Index
from sqlalchemy.orm import relationship
from sqlalchemy.ext.declarative import declarative_base

from .album import Base


class Photo(Base):
    """Individual image record with metadata and storage references"""
    __tablename__ = "photos"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    album_id = Column(String(36), ForeignKey("albums.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    date_taken = Column(DateTime, nullable=False)
    date_imported = Column(DateTime, nullable=False, default=datetime.utcnow)
    file_size = Column(Integer, nullable=False)
    thumbnail_path = Column(String(1000), nullable=False)
    display_order = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)

    # Relationships
    album = relationship("Album", back_populates="photos")

    # Constraints
    __table_args__ = (
        CheckConstraint('file_size > 0', name='ck_file_size_positive'),
        Index('idx_album_id_order', 'album_id', 'display_order'),
        Index('idx_date_taken', 'date_taken'),
    )

    def __repr__(self):
        return f"<Photo {self.filename}>"
