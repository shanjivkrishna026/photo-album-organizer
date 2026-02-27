# API Contract: Photo Endpoints

**Feature**: Photo Album Organization (`1-photo-albums`)  
**Phase**: 1 Design  
**Endpoint Group**: Photos  
**Base URL**: `http://localhost:8000/api`

---

## Overview

Photo endpoints handle fetching photos within albums, viewing photo details, and managing individual photos.

---

## GET /albums/{album_id}/photos

Retrieve paginated list of photos in an album (tile grid endpoint).

### Request

```http
GET /api/albums/660e8400-e29b-41d4-a716-446655440001/photos?limit=50&offset=0 HTTP/1.1
Host: localhost:8000
Accept: application/json
```

**Path Parameters**:
- `album_id` (UUID): Album to retrieve photos from

**Query Parameters**:
- `limit` (integer, optional, default: 50): Number of photos per page (max: 200)
- `offset` (integer, optional, default: 0): Pagination offset (0-based)

### Response

**Status**: `200 OK`

```json
{
  "success": true,
  "data": [
    {
      "id": "770e8400-e29b-41d4-a716-446655440001",
      "album_id": "660e8400-e29b-41d4-a716-446655440001",
      "filename": "IMG_0001.JPG",
      "date_taken": "2026-02-15T10:30:00Z",
      "thumbnail_path": "/thumbnails/770e8400-e29b-41d4-a716-446655440001.jpg",
      "display_order": 1
    },
    {
      "id": "770e8400-e29b-41d4-a716-446655440002",
      "album_id": "660e8400-e29b-41d4-a716-446655440001",
      "filename": "IMG_0002.JPG",
      "date_taken": "2026-02-15T10:35:00Z",
      "thumbnail_path": "/thumbnails/770e8400-e29b-41d4-a716-446655440002.jpg",
      "display_order": 2
    }
  ],
  "meta": {
    "total": 25,
    "limit": 50,
    "offset": 0,
    "page": 1
  }
}
```

**Response Fields**:
- `data` (array): List of photo objects
- `meta.total` (integer): Total photos in album
- `meta.limit` (integer): Limit used in this request
- `meta.offset` (integer): Offset used in this request
- `meta.page` (integer): Calculated page number (offset / limit + 1)

### Error Responses

**Status**: `404 Not Found` - Album does not exist

```json
{
  "success": false,
  "error": {
    "code": "ALBUM_NOT_FOUND",
    "message": "Album not found",
    "details": { "album_id": "660e8400-e29b-41d4-a716-446655440001" }
  }
}
```

**Status**: `400 Bad Request` - Invalid pagination parameters

```json
{
  "success": false,
  "error": {
    "code": "INVALID_PAGINATION",
    "message": "offset must be >= 0",
    "details": { "offset": -1 }
  }
}
```

### Implementation Notes

- Photos ordered by display_order (insertion order)
- Pagination enables lazy-loading for large albums (100+ photos)
- Thumbnails are served as HTTP URLs (built on frontend)
- Supports virtual scrolling with limit=10-50 and offset incrementing

---

## GET /photos/{photo_id}

Retrieve full photo details (for lightbox view).

### Request

```http
GET /api/photos/770e8400-e29b-41d4-a716-446655440001 HTTP/1.1
Host: localhost:8000
Accept: application/json
```

**Path Parameters**:
- `photo_id` (UUID): Photo ID

### Response

**Status**: `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "770e8400-e29b-41d4-a716-446655440001",
    "album_id": "660e8400-e29b-41d4-a716-446655440001",
    "filename": "IMG_0001.JPG",
    "date_taken": "2026-02-15T10:30:00Z",
    "date_imported": "2026-02-27T14:00:00Z",
    "file_size": 3500000,
    "thumbnail_path": "/thumbnails/770e8400-e29b-41d4-a716-446655440001.jpg",
    "preview_path": "/previews/770e8400-e29b-41d4-a716-446655440001_preview.jpg",
    "download_path": "/photos/770e8400-e29b-41d4-a716-446655440001.jpg",
    "display_order": 1,
    "created_at": "2026-02-27T14:00:00Z"
  }
}
```

**Response Fields**:
- `thumbnail_path`: 200x200px for grid display
- `preview_path`: 800x600px for lightbox display (generated on demand, cached)
- `download_path`: Full-resolution photo file path
- All file_size in bytes

### Error Responses

**Status**: `404 Not Found` - Photo does not exist

---

## DELETE /photos/{photo_id}

Remove a photo from the system (deletes file and database record).

### Request

```http
DELETE /api/photos/770e8400-e29b-41d4-a716-446655440001 HTTP/1.1
Host: localhost:8000
```

**Path Parameters**:
- `photo_id` (UUID): Photo to delete

### Response

**Status**: `204 No Content` (empty body)

```
HTTP/1.1 204 No Content
```

### Error Responses

**Status**: `404 Not Found` - Photo does not exist

### Implementation Notes

- Deletes photo file, thumbnail, and preview from disk
- Removes database record
- Updates Album.photo_count via delete cascade
- If album becomes empty after delete, album remains (not deleted)

---

## GET /thumbnails/{photo_id}.jpg

Retrieve thumbnail image file (200x200px proxy endpoint).

### Request

```http
GET /thumbnails/770e8400-e29b-41d4-a716-446655440001.jpg HTTP/1.1
Host: localhost:8000
Accept: image/jpeg
```

**Path Parameters**:
- `photo_id`: Photo ID (file served from disk cache or regenerated)

### Response

**Status**: `200 OK`

```
Content-Type: image/jpeg
Content-Length: 45000
Cache-Control: public, max-age=86400

[Binary JPEG image data]
```

### Error Responses

**Status**: `404 Not Found` - Thumbnail not found or photo deleted

### Implementation Notes

- Serves pre-generated thumbnail from disk cache
- CORS headers enabled for cross-origin frontend requests
- HTTP caching headers set (1 day default)

---

## GET /previews/{photo_id}_preview.jpg

Retrieve preview image file (800x600px for lightbox).

### Request

```http
GET /previews/770e8400-e29b-41d4-a716-446655440001_preview.jpg HTTP/1.1
Host: localhost:8000
Accept: image/jpeg
```

### Response

**Status**: `200 OK` - Serves cached preview or generates on-demand

### Implementation Notes

- Generated on first request and cached
- Used for lightbox/detail view
- Smaller than full photo but higher quality than thumbnail

---

## GET /photos/{photo_id}.jpg

Retrieve full-resolution photo file (browser download).

### Request

```http
GET /photos/770e8400-e29b-41d4-a716-446655440001.jpg HTTP/1.1
Host: localhost:8000
Accept: image/jpeg
```

### Response

**Status**: `200 OK` - Serves original photo file

```
Content-Type: image/jpeg
Content-Length: 3500000
Content-Disposition: attachment; filename="IMG_0001.JPG"

[Binary JPEG image data]
```

### Implementation Notes

- Serves original file without modification
- Content-Disposition header triggers download
- Browser can preview in new tab if opened directly

---

## Notes

- All timestamps in ISO 8601 UTC format
- File paths are relative URLs; full URLs constructed on frontend (e.g., `http://localhost:8000/thumbnails/...`)
- Image file size limits (100MB max per file, enforced on upload)
