# Research & Technology Decisions: Photo Album Organization

**Feature**: Photo Album Organization (`1-photo-albums`)  
**Generated**: Phase 0 Planning  
**Status**: Complete - All clarifications resolved

---

## 1. Frontend Architecture: Vite + Vanilla JavaScript

### Decision
**Use Vite with vanilla HTML/CSS/JavaScript, no framework (React/Vue/Svelte). Use native Web APIs for DOM manipulation and state management.**

### Rationale
- **Minimal Dependencies**: Aligns with project principle of minimal libraries
- **Performance**: No framework overhead; direct DOM control enables fine-grained optimization for tile grid rendering
- **Simplicity**: For photo album UI (cards, grids, drag-drop), native APIs sufficient and more efficient
- **Learning Curve**: Standard web APIs (DOM, Fetch, Drag-Drop) widely known; no framework-specific knowledge needed

### Technology Stack
- **Build Tool**: Vite 5+ (dev server, hot reload, optimized bundling)
- **Testing**: Vitest (lightweight, Jest-compatible, optimized for Vite)
- **Linting**: ESLint with airbnb-base config (JavaScript best practices)
- **CSS**: Vanilla CSS with CSS Grid for tiles, Flexbox for layout

### Component Architecture Pattern
**Module-based component model** (not Web Components):
```javascript
// src/components/PhotoGrid.js
export class PhotoGrid {
  constructor(containerSelector, apiClient) {
    this.container = document.querySelector(containerSelector);
    this.apiClient = apiClient;
    this.state = { photos: [], loading: false };
  }
  
  async render(albumId) {
    this.setState({ loading: true });
    const photos = await this.apiClient.getPhotos(albumId);
    this.setState({ photos });
    this.updateDOM();
  }
  
  setState(newState) {
    this.state = { ...this.state, ...newState };
  }
  
  updateDOM() {
    // Direct DOM updates via innerHTML or appendChild
  }
}
```

### State Management
- **Page State**: Stored in data attributes on DOM elements + simple JavaScript objects
- **Session State**: LocalStorage for user preferences (grid size, sort order)
- **API State**: Managed per-component with async/await

---

## 2. Backend: FastAPI with Python 3.11+

### Decision
**Use FastAPI (async Python web framework) with SQLAlchemy ORM for database access.**

### Rationale
- **Async Support**: Natural fit for I/O-bound operations (file uploads, image processing, database queries)
- **Automatic API Documentation**: FastAPI generates interactive Swagger docs
- **Type Hints**: Full support for Pydantic models (request/response validation)
- **Performance**: Benchmarked faster than Django/Flask for API workloads
- **Simplicity**: Less boilerplate than Flask/Django for building REST APIs

### Technology Stack
- **Framework**: FastAPI 0.100+
- **ASGI Server**: Uvicorn (production) or Hypercorn (development)
- **ORM**: SQLAlchemy 2.0+ (async engine with aiosqlite)
- **Image Processing**: Pillow 10+ (PIL), piexif (EXIF data extraction)
- **File Upload**: python-multipart
- **Validation**: Pydantic 2.0+
- **Logging**: Built-in logging + structlog (optional, Phase 2)

### API Design Pattern
- **RESTful Endpoints**: Resource-based URLs (/api/albums, /api/photos, /api/import)
- **Response Format**: JSON with consistent error schema
- **Pagination**: Limit/offset for photo grid loading
- **File Uploads**: Multipart form-data for POST /api/import

---

## 3. Database: SQLite with Local File Storage

### Decision
**Use SQLite embedded database (local .db file) for metadata; store image files on local filesystem.**

### Rationale
- **Deployment**: No server setup required; single file database
- **Offline**: Works without network connectivity (requirement in spec)
- **Single-User**: Photo library typically personal; no concurrent user scaling needed
- **Simplicity**: SQLAlchemy supports SQLite with minimal configuration
- **Permissions**: User can back up database file + image directory easily

### Database Configuration
```python
# config.py
DATABASE_URL = "sqlite:///./photo_albums.db"
ENGINE_OPTIONS = {
    "connect_args": {"check_same_thread": False},
    "echo": False,
    "future": True,
    "pool_pre_ping": True,
}

# Enable WAL mode for better concurrent access
# PRAGMA journal_mode = WAL;
```

### Key Design Decisions
- **WAL Mode**: Write-Ahead Logging for better performance under concurrent access (dev + background imports)
- **Foreign Keys**: Enforced at database level (PRAGMA foreign_keys = ON)
- **Indexes**: On `photo.date_taken`, `photo.album_id`, `album.date_group_id` for query performance

### Image Storage
- **Location**: Configurable directory (default: `~/.photo-albums/images/`)
- **Naming**: By UUID to avoid conflicts; preserve original filename in database
- **Thumbnails**: Stored in `~/.photo-albums/thumbnails/` (auto-regenerated if missing)
- **Sizes**: 200x200px (grid display), 800x600px (lightbox preview)

---

## 4. Photo Import & EXIF Handling

### Decision
**Synchronous import in Phase 1 (user waits); extract EXIF date_taken; fallback to import_date if metadata missing or invalid.**

### Rationale Phase 1
- **Simplicity**: Single-threaded import flow easier to test and debug
- **User Feedback**: Real-time progress feedback (count of imported photos)
- **Constraints**: <10,000 photos scope; import of 1000 photos typically <30 seconds
- **Fallback Strategy**: Import date is reasonable interim if EXIF unavailable (Phase 2 can add user prompts)

### Technology Decisions
- **EXIF Library**: Use `piexif` (pure Python, no external deps) for DateTime_Original tag
- **Fallback Order**:
  1. EXIF.DateTime_Original (tag 36867, TIFF tag 36867)
  2. EXIF.DateTime (tag 306)
  3. File modification time (os.stat().st_mtime)
  4. Current timestamp (fallback, logs warning)

### Image Processing
- **Pillow (PIL)**: Load, verify image format, generate thumbnails
- **Supported Formats**: JPEG, PNG, WEBP, GIF (single-frame), BMP
- **Validation**: Check file magic bytes + PIL.Image.open() verification
- **Thumbnail Generation**: 
  - Max-width 200px, max-height 200px (grid)
  - JPEG quality: 85 (balance size vs quality)
  - Format: Same as original or JPEG if animated

### Example Import Flow
```python
# services/photo_service.py
async def import_photos(files: List[UploadFile], desired_album_path: str):
    results = {"imported": 0, "failed": 0, "errors": []}
    
    for file in files:
        try:
            # 1. Load and validate image
            img_bytes = await file.read()
            img = Image.open(io.BytesIO(img_bytes))
            
            # 2. Extract EXIF date
            exif_date = extract_exif_date(img) or datetime.now()
            
            # 3. Save image file
            image_path = save_image_file(img_bytes, file.filename)
            
            # 4. Generate thumbnail
            thumbnail_path = generate_thumbnail(img, image_path)
            
            # 5. Create Photo record
            photo = Photo(
                filename=file.filename,
                file_path=str(image_path),
                date_taken=exif_date,
                date_imported=datetime.now(),
                file_size=len(img_bytes),
                thumbnail_path=str(thumbnail_path)
            )
            
            # 6. Auto-assign to album (create if needed)
            album = await album_service.get_or_create_album(exif_date)
            photo.album_id = album.id
            db.session.add(photo)
            results["imported"] += 1
            
        except Exception as e:
            results["failed"] += 1
            results["errors"].append({"file": file.filename, "error": str(e)})
    
    db.session.commit()
    return results
```

---

## 5. Drag-and-Drop Implementation

### Decision
**Use native HTML5 Drag and Drop API for desktop; mobile alternative deferred to Phase 2.**

### Technology
- **API**: HTML5 DataTransfer, dragstart/dragover/drop events
- **Performance**: Use `requestAnimationFrame` for drag preview updates (smooth 60fps)
- **Reordering**: Update `album.display_order` in database on drop

### Implementation Pattern
```javascript
// components/AlbumList.js
class AlbumList {
  constructor(container, apiClient) {
    this.container = container;
    this.apiClient = apiClient;
    this.setupDragListeners();
  }
  
  setupDragListeners() {
    this.container.addEventListener('dragstart', (e) => {
      const albumId = e.target.dataset.albumId;
      e.dataTransfer.effectAllowed = 'move';
      e.dataTransfer.setData('text/plain', albumId);
      e.target.classList.add('dragging');
    });
    
    this.container.addEventListener('dragover', (e) => {
      e.preventDefault();
      e.dataTransfer.dropEffect = 'move';
      // Visual feedback: highlight drop zone
    });
    
    this.container.addEventListener('drop', async (e) => {
      e.preventDefault();
      const draggedAlbumId = e.dataTransfer.getData('text/plain');
      const targetAlbumId = e.target.dataset.albumId;
      
      // Swap display_order via API
      await this.apiClient.reorderAlbums(draggedAlbumId, targetAlbumId);
      
      // Update UI
      this.render();
    });
  }
}
```

### Visual Feedback
- **Dragging State**: Opacity: 0.7, cursor: grabbing
- **Drop Zone**: Background color highlight, border highlight
- **Drop Preview**: Ghost image of dragged element

### Desktop vs Mobile
- **Desktop**: Native drag-drop events work well
- **Mobile (Phase 2)**: Consider:
  - Touch events (touchstart/touchmove/touchend) wrapper
  - OR: Buttons with "Move Up/Down"
  - OR: Swipe gestures for reordering

---

## 6. Thumbnail & Lazy-Loading Strategy

### Decision
**Pre-generate and cache thumbnails on import; use lazy-loading + intersection observer for tile grid; virtual scrolling for 100+ photos.**

### Thumbnail Caching
- **Disk Cache**: `~/.photo-albums/thumbnails/{photo_id}.jpg`
- **Versioning**: Regenerate if source image modified (check mtime)
- **Generation**: Async in background (Phase 2) or sync on import (Phase 1)

### Lazy-Loading Implementation
```javascript
// services/ThumbnailLoader.js
export class ThumbnailLoader {
  constructor(apiClient) {
    this.apiClient = apiClient;
    this.observer = new IntersectionObserver(
      (entries) => this.onIntersection(entries),
      { rootMargin: '100px' } // Start loading 100px before visible
    );
  }
  
  onIntersection(entries) {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        const photoId = entry.target.dataset.photoId;
        this.apiClient.getThumbnail(photoId)
          .then(url => entry.target.src = url);
        this.observer.unobserve(entry.target);
      }
    });
  }
  
  observeTile(element) {
    this.observer.observe(element);
  }
}
```

### Virtual Scrolling (100+ photos)
- **Library**: Use native browser capabilities + CSS `grid-auto-rows: 200px` for uniform sizing
- **Phase 1**: Simple pagination (load next 50 photos on scroll-to-bottom)
- **Phase 2**: Virtual scroll library if needed (react-window, vanilla-virtual-scroller)

---

## 7. API Contract & Error Handling

### API Response Format
```json
{
  "success": true,
  "data": { /* entity or list */ },
  "meta": { "total": 100, "page": 1 }
}
```

### Error Response Format
```json
{
  "success": false,
  "error": {
    "code": "IMPORT_FAILED",
    "message": "Image format not supported",
    "details": { "file": "photo.tiff" }
  }
}
```

### HTTP Status Codes
- `200 OK`: Successful GET/POST
- `201 Created`: Resource created
- `400 Bad Request`: Validation error (invalid date, unsupported format)
- `404 Not Found`: Album/photo not found
- `500 Internal Server Error`: Unexpected error (log stack trace)

---

## 8. Testing Strategy

### Backend Testing (TDD)
**Unit Tests**:
- Photo date extraction (EXIF, fallback logic)
- Album grouping by date
- Thumbnail generation validation
- API input validation (Pydantic schemas)

**Integration Tests**:
- Import flow (file → DB → thumbnail)
- Album reordering persistence
- Date grouping with mixed-date photos

**Test Data**: Sample JPEG files with various EXIF dates (no date, future date, old date)

### Frontend Testing
**Unit Tests**:
- Photo grid DOM rendering
- Drag-drop event handlers
- API client request/response handling
- Thumbnail lazy-loading trigger

**Integration Tests**:
- Import flow (upload → grid render)
- Album reorder flow (drag → API call → grid update)

**Testing Library**: Vitest + JSDOM

### Performance Testing
- Load test: 100+ photos → measure tile render time
- Drag test: Reorder 50 albums → measure interaction latency
- Scroll test: Virtual scroll → measure frame rate

---

## 9. Development Environment Setup

### Backend
```bash
python -m venv venv
source venv/bin/activate  # or: venv\Scripts\activate on Windows
pip install fastapi uvicorn sqlalchemy aiosqlite pillow piexif python-multipart pytest pytest-asyncio

# Run
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend
```bash
npm create vite@latest frontend -- --template vanilla
cd frontend
npm install
npm run dev  # Vite dev server on http://localhost:5173
```

### Database
```bash
# Auto-created on first FastAPI startup via SQLAlchemy
# Location: backend/photo_albums.db
```

---

## 10. Phase 1 Success Criteria Check

| Criteria | Technology Decision | Validation Method |
|----------|------------|------------------|
| SC-001: 100+ photos, no lag | Virtual scroll + lazy-load | Load time tests |
| SC-002: 200ms drag response | Native HTML5 drag API + requestAnimationFrame | Performance profiling |
| SC-003: <1s album load | Thumbnail pre-gen + pagination | Benchmark test |
| SC-004: 95% correct import | EXIF parsing + fallback logic | Test suite |
| SC-005: 50+ albums smooth | CSS Grid + virtual scroll | Load test 50 albums |
| SC-006: 100% persistence | SQLAlchemy + SQLite transactions | Restart persistence test |
| SC-007: Responsive 320-2560px | CSS Grid + Flexbox media queries | Manual testing + screenshot tests |
| SC-008: UX survey | Intuitive tile UI + clear errors | Post-implementation survey |

---

## Risks & Mitigations

| Risk | Mitigation |
|------|-----------|
| SQLite concurrent access issues | WAL mode + connection pooling in Phase 2 |
| Large image files (>10MB) slow import | Add file size validation + compression option in Phase 2 |
| EXIF parsing fails for some formats | Comprehensive test suite with real-world images |
| Drag-drop lag on 50+ albums | Profile with Chrome DevTools; optimize if needed |
| Mobile touch interactions unclear | Defer to Phase 2 with user feedback from Phase 1 |

---

**Status**: ✅ **COMPLETE** - All Phase 0 research done. Ready to proceed to Phase 1 (data-model.md, contracts/, quickstart.md).
