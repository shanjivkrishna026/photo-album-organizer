# API Contract: Import Endpoint

**Feature**: Photo Album Organization (`1-photo-albums`)  
**Phase**: 1 Design  
**Endpoint Group**: Import  
**Base URL**: `http://localhost:8000/api`

---

## Overview

Import endpoint handles multipart file upload, EXIF parsing, thumbnail generation, and automatic album assignment.

---

## POST /import

Upload and import photos into the system.

### Request

```http
POST /api/import HTTP/1.1
Host: localhost:8000
Content-Type: multipart/form-data

------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="files"; filename="IMG_0001.JPG"
Content-Type: image/jpeg

[Binary JPEG data]
------WebKitFormBoundary7MA4YWxkTrZu0gW
Content-Disposition: form-data; name="files"; filename="IMG_0002.JPG"
Content-Type: image/jpeg

[Binary JPEG data]
------WebKitFormBoundary7MA4YWxkTrZu0gW--
```

**Body**:
- `files` (multipart/form-data, required): Array of image files to upload (multiple allowed, 1-100 files per request)

**Query Parameters** (optional):
- `create_albums` (boolean, default: true): Auto-create albums by date if not exist
- `target_album_id` (UUID, optional): Force all photos into specific album (ignores date grouping for Phase 2)

### Response

**Status**: `200 OK`

```json
{
  "success": true,
  "data": {
    "imported": 2,
    "failed": 0,
    "total": 2,
    "results": [
      {
        "filename": "IMG_0001.JPG",
        "status": "success",
        "photo_id": "770e8400-e29b-41d4-a716-446655440001",
        "album_id": "660e8400-e29b-41d4-a716-446655440001",
        "date_taken": "2026-02-15T10:30:00Z",
        "file_size": 3500000
      },
      {
        "filename": "IMG_0002.JPG",
        "status": "success",
        "photo_id": "770e8400-e29b-41d4-a716-446655440002",
        "album_id": "660e8400-e29b-41d4-a716-446655440001",
        "date_taken": "2026-02-15T10:35:00Z",
        "file_size": 4200000
      }
    ]
  },
  "meta": {
    "total_imported_bytes": 7700000,
    "processing_time_ms": 2345
  }
}
```

**Response Fields**:
- `imported` (integer): Number of successfully imported photos
- `failed` (integer): Number of failed imports
- `total` (integer): Total files processed
- `results` (array): Per-file import result:
  - `filename` (string): Original filename
  - `status` (enum): "success" or "error"
  - `photo_id` (UUID): ID of created Photo record
  - `album_id` (UUID): Album assigned (auto-created from date)
  - `date_taken` (datetime): Extracted or inferred date
  - `file_size` (integer): File size in bytes (for validation)
- `meta.total_imported_bytes`: Sum of successfully imported file sizes
- `meta.processing_time_ms`: Total import processing time

### Error Response (Partial Failure)

**Status**: `200 OK` (even if some files fail)

```json
{
  "success": true,
  "data": {
    "imported": 1,
    "failed": 1,
    "total": 2,
    "results": [
      {
        "filename": "IMG_0001.JPG",
        "status": "success",
        "photo_id": "770e8400-e29b-41d4-a716-446655440001",
        ...
      },
      {
        "filename": "IMG_0003.TIFF",
        "status": "error",
        "error_code": "UNSUPPORTED_FORMAT",
        "error_message": "Image format not supported: TIFF"
      }
    ]
  }
}
```

### Error Response (Complete Failure)

**Status**: `400 Bad Request` - No valid files provided

```json
{
  "success": false,
  "error": {
    "code": "NO_FILES",
    "message": "No files provided in request",
    "details": {}
  }
}
```

**Status**: `413 Payload Too Large` - File exceeds size limit

```json
{
  "success": false,
  "error": {
    "code": "FILE_TOO_LARGE",
    "message": "File exceeds maximum size limit (100MB)",
    "details": { "filename": "large_photo.JPG", "file_size": 150000000 }
  }
}
```

**Status**: `429 Too Many Requests` - Too many files in single request

```json
{
  "success": false,
  "error": {
    "code": "TOO_MANY_FILES",
    "message": "Maximum 100 files per import request",
    "details": { "file_count": 150 }
  }
}
```

**Status**: `500 Internal Server Error` - Unexpected error

```json
{
  "success": false,
  "error": {
    "code": "IMPORT_ERROR",
    "message": "Unexpected error during import",
    "details": { "error": "Database connection failed" }
  }
}
```

### Supported Image Formats

| Format | MIME Type | Support | Notes |
|--------|-----------|---------|-------|
| JPEG | image/jpeg | ✅ Yes | Primary format; EXIF supported |
| PNG | image/png | ✅ Yes | EXIF optional; PNG metadata supported |
| WEBP | image/webp | ✅ Yes | EXIF support varies |
| GIF | image/gif | ✅ Yes (single frame only) | Multi-frame GIFs use first frame |
| BMP | image/bmp | ✅ Yes | No EXIF support |
| TIFF | image/tiff | ⚠️ No | Too large; Phase 2 consideration |

---

## EXIF Date Extraction Logic

Processing order (fallback chain):

1. **EXIF DateTime_Original** (tag 36867)
   - Format: YYYY:MM:DD HH:MM:SS
   - Most accurate (photo capture time)
   - Example: `2026:02:15 10:30:45`

2. **EXIF DateTime** (tag 306)
   - Format: YYYY:MM:DD HH:MM:SS
   - Fallback if Original not present
   - Slightly less reliable

3. **EXIF DateTimeDigitized** (tag 36868)
   - Backup EXIF field

4. **File Modification Time** (filesystem metadata)
   - When EXIF data missing or invalid
   - `os.stat().st_mtime` converted to UTC
   - Reasonable estimate for file creation

5. **Import Timestamp** (current time)
   - Final fallback if all else fails
   - Logs warning to indicate data loss
   - Assigns to "Today" date group

### Validation Rules

- **Year Range**: 1990 ≤ year ≤ 2099
  - If outside range, skip to next source
  - If all sources out of range, use current time

- **Future Dates**: Accepted (user may upload photos taken in future)
  - Creates date group for future year/month
  - Logs notice for visibility

- **Invalid Date Strings**: Caught and logged
  - Skipped; tries next source
  - Example: malformed EXIF datetime string

---

## Auto-Album Creation

When `create_albums=true` (default):

1. Extract `date_taken` from first photo in batch
2. Generate album name: `f"{calendar.month_name[month]} {year}"` (e.g., "February 2026")
3. Check if album already exists for DateGroup(year, month)
   - If yes: reuse existing album
   - If no: create new album + DateGroup if needed
4. Assign all photos in batch to album (if same month)
   - If photos span multiple months: create albums per month

### Example

Importing 5 photos:
- `IMG_0001.JPG`: date_taken = 2026-02-15 → Album "February 2026" (new)
- `IMG_0002.JPG`: date_taken = 2026-02-20 → Album "February 2026" (reuse)
- `IMG_0003.JPG`: date_taken = 2026-01-10 → Album "January 2026" (new)
- `IMG_0004.JPG`: date_taken = 2026-01-05 → Album "January 2026" (reuse)
- `IMG_0005.JPG`: date_taken = no EXIF, import date = 2026-02-27 → Album "February 2026"

Result: 3 photos → "February 2026" album, 2 photos → "January 2026" album

---

## Thumbnail Generation

For each imported photo:

1. Load image with Pillow
2. Generate thumbnail: max(200px, 200px) with aspect ratio preservation
3. Save as JPEG with quality=85 to `thumbnails/{photo_id}.jpg`
4. Record path in Photo.thumbnail_path

**Timing**:
- Phase 1: Synchronous (user waits during import, <2s per photo typically)
- Phase 2: Could move to background queue if needed

---

## Implementation Notes

- **Atomic Import**: All-or-nothing per file (one file failure doesn't block others)
- **Storage**: Files saved to configured directory (default: `~/.photo-albums/images/`)
- **Naming**: Saves with UUID + extension to avoid conflicts; preserves original filename in database
- **Concurrency**: Single import request is sequential; multiple concurrent requests supported
- **Validation**: File magic bytes checked before MIME type; Pillow validation on load
- **Error Logging**: All failures logged with stack trace for debugging
- **Progress**: Considering WebSocket updates for long imports (Phase 2)

---

## Example Usage (Frontend)

```javascript
// JavaScript example: upload 3 photos to import endpoint
async function importPhotos(files) {
  const formData = new FormData();
  files.forEach(file => {
    formData.append('files', file);
  });
  
  const response = await fetch('http://localhost:8000/api/import', {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  
  if (result.success) {
    console.log(`Imported ${result.data.imported} of ${result.data.total} photos`);
    result.data.results.forEach(r => {
      if (r.status === 'success') {
        console.log(`✓ ${r.filename} → Album ${r.album_id}`);
      } else {
        console.error(`✗ ${r.filename}: ${r.error_message}`);
      }
    });
  }
}
```

---

## Notes

- All timestamps in ISO 8601 UTC format
- File sizes in bytes
- Processing times in milliseconds
- UUIDs as strings
