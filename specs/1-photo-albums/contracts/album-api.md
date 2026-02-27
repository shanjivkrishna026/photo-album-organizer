# API Contract: Album Endpoints

**Feature**: Photo Album Organization (`1-photo-albums`)  
**Phase**: 1 Design  
**Endpoint Group**: Albums  
**Base URL**: `http://localhost:8000/api`

---

## Overview

Album endpoints handle fetching albums grouped by date, reordering albums, and managing album properties.

---

## GET /albums

Retrieve all albums grouped by date, in display order. Main endpoint for rendering the album view.

### Request

```http
GET /api/albums HTTP/1.1
Host: localhost:8000
Accept: application/json
```

**Query Parameters**: None (Phase 2: add filtering/search)

### Response

**Status**: `200 OK`

**Body**:
```json
{
  "success": true,
  "data": [
    {
      "date_group": {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "year": 2026,
        "month": 2,
        "display_order": 1
      },
      "albums": [
        {
          "id": "660e8400-e29b-41d4-a716-446655440001",
          "name": "February 2026",
          "display_order": 1,
          "photo_count": 25,
          "thumbnail_path": "/thumbnails/660e8400-e29b-41d4-a716-446655440001.jpg",
          "created_at": "2026-02-15T10:00:00Z",
          "modified_at": "2026-02-27T14:30:00Z"
        },
        {
          "id": "660e8400-e29b-41d4-a716-446655440002",
          "name": "Earlier February",
          "display_order": 2,
          "photo_count": 12,
          "thumbnail_path": "/thumbnails/660e8400-e29b-41d4-a716-446655440002.jpg",
          "created_at": "2026-02-01T10:00:00Z",
          "modified_at": "2026-02-15T09:00:00Z"
        }
      ]
    },
    {
      "date_group": {
        "id": "550e8400-e29b-41d4-a716-446655440001",
        "year": 2026,
        "month": 1,
        "display_order": 2
      },
      "albums": [
        {
          "id": "660e8400-e29b-41d4-a716-446655440003",
          "name": "January 2026",
          "display_order": 1,
          "photo_count": 45,
          "thumbnail_path": "/thumbnails/660e8400-e29b-41d4-a716-446655440003.jpg",
          "created_at": "2026-01-10T10:00:00Z",
          "modified_at": "2026-02-01T09:00:00Z"
        }
      ]
    }
  ],
  "meta": {
    "total_albums": 3,
    "total_photos": 82
  }
}
```

**Response Fields**:
- `success` (boolean): Operation success flag
- `data` (array): List of date_group objects, each containing albums sorted by display_order
- `meta` (object): Summary statistics

### Error Responses

**Status**: `500 Internal Server Error`

```json
{
  "success": false,
  "error": {
    "code": "DATABASE_ERROR",
    "message": "Failed to retrieve albums",
    "details": {}
  }
}
```

### Implementation Notes

- Albums grouped and ordered by DateGroup.display_order, then Album.display_order within group
- Thumbnails are served as HTTP URLs (e.g., `/thumbnails/{photo_id}.jpg`)
- photo_count is denormalized from Photo records for performance

---

## POST /albums/{album_id}/reorder

Reorder an album by updating its display_order within its date group.

### Request

```http
POST /api/albums/660e8400-e29b-41d4-a716-446655440001/reorder HTTP/1.1
Host: localhost:8000
Content-Type: application/json

{
  "new_display_order": 2
}
```

**Path Parameters**:
- `album_id` (UUID): ID of album to reorder

**Body**:
- `new_display_order` (integer): New position within date group (1-based)

### Response

**Status**: `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "name": "February 2026",
    "display_order": 2,
    "photo_count": 25,
    "thumbnail_path": "/thumbnails/660e8400-e29b-41d4-a716-446655440001.jpg",
    "created_at": "2026-02-15T10:00:00Z",
    "modified_at": "2026-02-27T14:45:00Z"
  }
}
```

### Error Responses

**Status**: `404 Not Found`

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

**Status**: `400 Bad Request`

```json
{
  "success": false,
  "error": {
    "code": "INVALID_ORDER",
    "message": "Display order must be >= 1",
    "details": { "new_display_order": 0 }
  }
}
```

### Implementation Notes

- Validates `new_display_order` is within valid range (1 to album_count in date_group)
- Adjusts other albums' display_order to maintain sequence
- Updates album.modified_at to current time
- Operation is atomic (single database transaction)

---

## GET /albums/{album_id}

Get a single album by ID (used in detail view, if needed).

### Request

```http
GET /api/albums/660e8400-e29b-41d4-a716-446655440001 HTTP/1.1
Host: localhost:8000
Accept: application/json
```

**Path Parameters**:
- `album_id` (UUID): Album ID

### Response

**Status**: `200 OK`

```json
{
  "success": true,
  "data": {
    "id": "660e8400-e29b-41d4-a716-446655440001",
    "name": "February 2026",
    "date_group_id": "550e8400-e29b-41d4-a716-446655440000",
    "display_order": 1,
    "photo_count": 25,
    "thumbnail_path": "/thumbnails/660e8400-e29b-41d4-a716-446655440001.jpg",
    "created_at": "2026-02-15T10:00:00Z",
    "modified_at": "2026-02-27T14:30:00Z"
  }
}
```

### Error Responses

**Status**: `404 Not Found` - Album does not exist

---

## Notes

- All timestamps are in ISO 8601 format (UTC)
- UUIDs are returned as strings
- Thumbnail paths are relative to server root; full URLs constructed on frontend
