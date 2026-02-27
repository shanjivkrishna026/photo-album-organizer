# Data Model: Photo Album Organization

**Feature**: Photo Album Organization (`1-photo-albums`)  
**Phase**: 1 Design  
**Generated**: 2026-02-27  
**Status**: Design ready for implementation

---

## Entity Relationship Diagram

```
┌─────────────────────┐
│     DateGroup       │
├─────────────────────┤
│ id (PK)             │
│ year                │ (Integer, e.g. 2026)
│ month               │ (Integer, 1-12)
│ display_order       │ (Integer, for sorting)
│ created_at          │
└──────────┬──────────┘
           │ 1
           │
           │ N
┌──────────v──────────┐          ┌─────────────────────┐
│      Album          │          │       Photo         │
├─────────────────────┤          ├─────────────────────┤
│ id (PK)             │◄─────────│ id (PK)             │
│ date_group_id (FK)  │    N     │ album_id (FK)       │
│ name                │          │ filename            │
│ display_order       │          │ file_path           │
│ photo_count         │          │ date_taken          │
│ thumbnail_path      │          │ date_imported       │
│ created_at          │          │ file_size           │
│ modified_at         │          │ thumbnail_path      │
└─────────────────────┘          │ display_order       │
                                 │ created_at          │
                                 └─────────────────────┘
```

---

## Entity Definitions

### DateGroup

**Purpose**: Logical temporal grouping of albums (e.g., "February 2026", "January 2026")

**Fields**:

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key; generated on create |
| `year` | Integer (4 digits) | NO | Year value (2024, 2025, 2026, etc.) |
| `month` | Integer (1-12) | NO | Month value |
| `display_order` | Integer | NO | Position for sorting (ascending); updated on album reorder |
| `created_at` | DateTime | NO | Timestamp of group creation |

**Constraints**:
- PRIMARY KEY: `id`
- UNIQUE: `(year, month)` - Only one date group per year-month combination
- INDEX: `display_order` for efficient sorting

**Business Rules**:
- Auto-created when first photo with a given date is imported
- Deleted if no albums remain in group (cascade from Album.date_group_id)
- display_order recalculated when albums within group are reordered

**Example Data**:
```
| id                    | year | month | display_order | created_at           |
|---------------------- |------|-------|---------------|----------------------|
| 550e8400-e29b-41d4... | 2026 | 2     | 1              | 2026-02-01T00:00:00Z |
| 550e8400-e29b-41d4... | 2026 | 1     | 2              | 2026-01-01T00:00:00Z |
| 550e8400-e29b-41d4... | 2025 | 12    | 3              | 2025-12-01T00:00:00Z |
```

---

### Album

**Purpose**: Container for photos, grouped by date capture or import

**Fields**:

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key; generated on create |
| `date_group_id` | UUID (FK) | NO | Reference to DateGroup; determines visual grouping |
| `name` | String (255) | NO | Album name; auto-generated from date or user-input |
| `display_order` | Integer | NO | Position within date group; updated on drag-drop |
| `photo_count` | Integer | NO | Denormalized count; updated on photo add/delete |
| `thumbnail_path` | String (500) | YES | Path to first photo's thumbnail (for album card preview) |
| `created_at` | DateTime | NO | Timestamp of album creation |
| `modified_at` | DateTime | NO | Updated on any album change (reorder, photo add/delete) |

**Constraints**:
- PRIMARY KEY: `id`
- FOREIGN KEY: `date_group_id` references `DateGroup(id)` ON DELETE CASCADE
- INDEX: `date_group_id` for querying albums by date group
- INDEX: `display_order` for sorting within date group
- CHECK: `photo_count >= 0`

**Business Rules**:
- Albums are **flat** (never nested within other albums)
- Album name defaults to formatted date (e.g., "February 2026", "Feb 15, 2026")
- Cannot be deleted while containing photos (must delete all photos first, or cascade delete)
- display_order is relative to date_group (each group starts at order 1)

**Example Data**:
```
| id                    | date_group_id         | name             | display_order | photo_count | thumbnail_path                   | created_at           | modified_at          |
|----------------------|----------------------|-----------------|---------------|-------------|----------------------------------|----------------------|----------------------|
| 660e8400-e29b-41d4... | 550e8400-e29b-41d4... | February 2026   | 1              | 25          | /thumbnails/123e4567-e89b-41d4 | 2026-02-15T10:00:00Z | 2026-02-27T14:30:00Z |
| 660e8400-e29b-41d4... | 550e8400-e29b-41d4... | Feb (older)     | 2              | 12          | /thumbnails/223e4567-e89b-41d4 | 2026-02-01T10:00:00Z | 2026-02-15T09:00:00Z |
```

---

### Photo

**Purpose**: Individual image record with metadata and storage references

**Fields**:

| Field | Type | Nullable | Description |
|-------|------|----------|-------------|
| `id` | UUID | NO | Primary key; generated on create |
| `album_id` | UUID (FK) | NO | Reference to Album; determines which album contains this photo |
| `filename` | String (500) | NO | Original filename (user-facing, for reference) |
| `file_path` | String (1000) | NO | Full path to image file on disk |
| `date_taken` | DateTime | NO | Date photo was captured (from EXIF) or import date if missing |
| `date_imported` | DateTime | NO | Timestamp when photo was imported into system |
| `file_size` | Integer | NO | File size in bytes |
| `thumbnail_path` | String (1000) | NO | Full path to generated thumbnail on disk |
| `display_order` | Integer | NO | Position within album (for sorting if user manually orders photos) |
| `created_at` | DateTime | NO | System timestamp of record creation |

**Constraints**:
- PRIMARY KEY: `id`
- FOREIGN KEY: `album_id` references `Album(id)` ON DELETE CASCADE
- INDEX: `album_id` for querying photos within album
- INDEX: `date_taken` for date-based searches
- INDEX: `display_order` for photo ordering within album
- CHECK: `file_size > 0`

**Business Rules**:
- file_path and thumbnail_path are absolute paths on local filesystem
- date_taken is determined by EXIF DateTime_Original → DateTime → file mtime → current time (fallback)
- Photos cannot exist without an album (album_id is NOT NULL)
- display_order typically matches insertion order; can be manually reordered (Phase 2 enhancement)

**Example Data**:
```
| id                    | album_id              | filename         | file_path                    | date_taken           | date_imported        | file_size | thumbnail_path                   | display_order | created_at           |
|----------------------|----------------------|-----------------|------------------------------|----------------------|----------------------|-----------|----------------------------------|---------------|----------------------|
| 770e8400-e29b-41d4... | 660e8400-e29b-41d4... | IMG_0001.JPG   | /home/user/.../IMG_0001.JPG  | 2026-02-15T10:30:00Z | 2026-02-27T14:00:00Z | 3500000   | /thumbnails/770e8400-e29b-41d4 | 1              | 2026-02-27T14:00:00Z |
| 770e8400-e29b-41d4... | 660e8400-e29b-41d4... | IMG_0002.JPG   | /home/user/.../IMG_0002.JPG  | 2026-02-15T10:35:00Z | 2026-02-27T14:00:00Z | 4200000   | /thumbnails/770e8400-e29b-41d4 | 2              | 2026-02-27T14:00:00Z |
```

---

## Schema DDL

### SQLAlchemy Models (Python)

```python
# models/date_group.py
from sqlalchemy import Column, Integer, DateTime, UniqueConstraint, Index
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

class DateGroup(Base):
    __tablename__ = "date_groups"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    year = Column(Integer, nullable=False)
    month = Column(Integer, nullable=False)  # 1-12
    display_order = Column(Integer, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    albums = relationship("Album", back_populates="date_group", cascade="all, delete-orphan")
    
    __table_args__ = (
        UniqueConstraint('year', 'month', name='uq_year_month'),
        Index('idx_display_order', 'display_order'),
    )

# models/album.py
class Album(Base):
    __tablename__ = "albums"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    date_group_id = Column(String(36), ForeignKey("date_groups.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    display_order = Column(Integer, nullable=False)
    photo_count = Column(Integer, default=0, nullable=False)
    thumbnail_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    modified_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    
    # Relationships
    date_group = relationship("DateGroup", back_populates="albums")
    photos = relationship("Photo", back_populates="album", cascade="all, delete-orphan")
    
    __table_args__ = (
        Index('idx_date_group_id', 'date_group_id'),
        Index('idx_display_order', 'display_order'),
        CheckConstraint('photo_count >= 0', name='ck_photo_count_positive'),
    )

# models/photo.py
class Photo(Base):
    __tablename__ = "photos"
    
    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    album_id = Column(String(36), ForeignKey("albums.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(500), nullable=False)
    file_path = Column(String(1000), nullable=False)
    date_taken = Column(DateTime, nullable=False)
    date_imported = Column(DateTime, default=datetime.utcnow, nullable=False)
    file_size = Column(Integer, nullable=False)
    thumbnail_path = Column(String(1000), nullable=False)
    display_order = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Relationships
    album = relationship("Album", back_populates="photos")
    
    __table_args__ = (
        Index('idx_album_id', 'album_id'),
        Index('idx_date_taken', 'date_taken'),
        Index('idx_display_order', 'display_order'),
        CheckConstraint('file_size > 0', name='ck_file_size_positive'),
    )
```

---

## Validation Rules

### DateGroup
- `year`: 1990 ≤ year ≤ 2099 (reasonable photo date range)
- `month`: 1 ≤ month ≤ 12
- `display_order`: ≥ 1

### Album
- `name`: 1 ≤ length ≤ 255 characters; trim whitespace
- `display_order`: ≥ 1
- `photo_count`: ≥ 0; auto-calculated from Photo count
- `date_group_id`: Must reference existing DateGroup

### Photo
- `filename`: 1 ≤ length ≤ 500; preserve original filename
- `file_path`: Valid absolute path; file must exist
- `date_taken`: 1990 ≤ year ≤ 2100 (accept future dates for clarity); if invalid EXIF, use import date or current time
- `file_size`: > 0 and ≤ 100MB (validation in service layer)
- `thumbnail_path`: Valid path; file should exist (regenerated if missing)
- `album_id`: Must reference existing Album
- `display_order`: ≥ 0; defaults to insertion order

---

## Indexes & Query Optimization

### Critical Queries

**Q1: Get all albums grouped by date (main view)**
```sql
SELECT dg.year, dg.month, a.* FROM albums a
JOIN date_groups dg ON a.date_group_id = dg.id
ORDER BY dg.display_order, a.display_order
```
**Index**: `(date_group_id, display_order)` on `Album`; `display_order` on `DateGroup`

**Q2: Get photos in album (tile grid)**
```sql
SELECT * FROM photos WHERE album_id = ? ORDER BY display_order
LIMIT ? OFFSET ?
```
**Index**: `(album_id, display_order)` on `Photo`

**Q3: Find albums for a date range (date grouping)**
```sql
SELECT * FROM photos WHERE date_taken BETWEEN ? AND ?
```
**Index**: `date_taken` on `Photo` for range queries

---

## Data Consistency & Referential Integrity

### Foreign Keys
- `Album.date_group_id` → `DateGroup.id` (ON DELETE CASCADE)
- `Photo.album_id` → `Album.id` (ON DELETE CASCADE)

### Cascading Deletes
- Delete DateGroup → all albums in group → all photos in albums deleted
- Delete Album → all photos in album deleted
- Delete Photo → update Album.photo_count

### Denormalization
- `Album.photo_count` for quick stats display
  - **Maintenance**: Incremented on Photo.create(), decremented on Photo.delete()
  - **Integrity**: Verified in service layer; corrected on startup if mismatch

---

## Migration Path (Alembic - Phase 2)

For future versions:
```bash
alembic init alembic
alembic revision --autogenerate -m "Initial schema"
alembic upgrade head
```

Current Phase 1: SQLAlchemy auto-creates schema on first startup if not exists.

---

**Status**: ✅ **COMPLETE** - Data model ready for backend implementation
