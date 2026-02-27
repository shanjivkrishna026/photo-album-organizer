# Implementation Plan: Photo Album Organization

**Branch**: `1-photo-albums` | **Date**: 2026-02-27 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/1-photo-albums/spec.md`

## Summary

Build a web-based photo album organizer that allows users to browse photos organized into albums grouped by date, reorganize albums via drag-and-drop on the main page, and import photos with automatic date-based album assignment. Core MVP includes photo tile browsing (P1) and photo import (P1), with date grouping and drag-and-drop reorganization following as Phase 1B enhancements (P2). The application uses a Vite frontend (vanilla HTML/CSS/JS) communicating with a FastAPI Python backend, storing image metadata in SQLite and local image files on disk.

## Technical Context

**Language/Version**: 
- Frontend: JavaScript (ES2020+)
- Backend: Python 3.11+

**Primary Dependencies**: 
- Frontend: Vite (build tool), no UI framework
- Backend: FastAPI, SQLAlchemy ORM, Pillow (image processing), python-multipart

**Storage**: 
- Metadata: SQLite (local database)
- Images: Local filesystem (user-specified directory)

**Testing**: 
- Frontend: Jest or Vitest for unit/integration tests
- Backend: pytest with pytest-asyncio for async tests

**Target Platform**: 
- Desktop web application (Electron or browser-based, requires clarification for Phase 2)
- Responsive design: mobile (320px) to desktop (2560px)

**Project Type**: Web application (full-stack)

**Performance Goals**: 
- Album view load: <1 second for 100+ photos (SC-003)
- Drag-drop interaction: <200ms response (SC-002)
- Thumbnail scroll: no UI blocking (FR-008)
- Responsive grid: adapts 320px-2560px (SC-007)

**Constraints**: 
- <100MB memory footprint for typical usage
- Offline-capable (all local storage)
- No cloud dependencies
- No external authentication required

**Scale/Scope**: 
- Initial scope: <10,000 photos per installation
- Albums: 50+ manageable smoothly (SC-005)
- Database schema: Album, Photo, DateGroup entities

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Mini-Project Constitution Compliance

#### Principle I: Code Quality Standards
- **Status**: ✅ **PASS**
- **Plan**: All code will follow style guides (ESLint for JS, Black/isort for Python), include type hints, maintain <10 cyclomatic complexity for functions, enforce DRY principle through component/service extraction
- **Verification**: Automated linting + code review checklist

#### Principle II: Test-Driven Development (NON-NEGOTIABLE)
- **Status**: ✅ **PASS** (with minor caveat noted below)
- **Plan**: TDD mandatory for backend API endpoints and data models. Frontend components require unit tests for tile rendering, drag-drop logic, and API integration. Integration tests for album import flow and thumbnail loading
- **Test Coverage Target**: 100% for models/services, 80%+ for UI components
- **Note**: Frontend E2E testing deferred to Phase 2 after basic functionality stabilizes

#### Principle III: User Experience Consistency
- **Status**: ✅ **PASS**
- **Plan**: Consistent tile grid across all screen sizes (responsive), unified error messaging in UI (clear, actionable), accessible color contrasts (WCAG 2.1 AA), keyboard navigation for albums and tiles, drag-drop visual feedback (highlight/shadow)
- **Verification**: UX audit checklist, accessibility testing with axe/Pa11y tools

#### Principle IV: Performance Requirements
- **Status**: ✅ **PASS**
- **Plan**: Explicit performance targets defined in spec (SC-002, SC-003, SC-005). Backend: optimized SQLite queries with indexes on date/album_id. Frontend: lazy-load thumbnails, virtual scrolling for large tile grids, efficient drag-drop with requestAnimationFrame. Monitor via Chrome DevTools metrics and backend request timing
- **Optimization**: Data-driven; profile before optimizing non-bottlenecks

#### Principle V: Observability & Monitoring
- **Status**: ✅ **PASS**
- **Plan**: Backend: structured logging with traceable request IDs, error context capture. Frontend: error boundary, console logging for import/scroll events. SQLite query logging in development. Simple metrics: import success rate, avg tile load time
- **Deployment**: Logs written to file; errors captured with full stack trace

### Constitution Violations: None Identified
**Complexity Justification Required**: N/A - design is straightforward, adheres to all principles

**Recommendation**: ✅ **PROCEED** - Design passes all constitutional gates

---

## Project Structure

### Documentation (this feature)

```text
specs/1-photo-albums/
├── spec.md              # Feature specification
├── plan.md              # This file
├── research.md          # Phase 0: Technology & architecture research
├── data-model.md        # Phase 1: Data schema and entity definitions
├── quickstart.md        # Phase 1: Setup and local development guide
├── contracts/           # Phase 1: API contracts
│   ├── album-api.md
│   ├── photo-api.md
│   └── import-api.md
└── checklists/
    └── requirements.md  # Quality checklist
```

### Source Code (repository root)

```text
photo-albums-app/
├── backend/
│   ├── src/
│   │   ├── main.py                    # FastAPI app entry point
│   │   ├── config.py                  # Configuration, database setup
│   │   ├── models/
│   │   │   ├── album.py              # Album ORM model
│   │   │   ├── photo.py              # Photo ORM model
│   │   │   └── date_group.py         # DateGroup ORM model
│   │   ├── schemas/
│   │   │   ├── album.py              # Pydantic schemas (request/response)
│   │   │   └── photo.py
│   │   ├── services/
│   │   │   ├── album_service.py      # Album business logic
│   │   │   ├── photo_service.py      # Photo management, import logic
│   │   │   ├── date_group_service.py # Date grouping logic
│   │   │   └── image_processor.py    # Thumbnail generation, EXIF parsing
│   │   ├── api/
│   │   │   ├── albums.py            # Album endpoints
│   │   │   ├── photos.py            # Photo endpoints
│   │   │   └── import.py            # Import endpoints
│   │   └── utils/
│   │       ├── logger.py            # Logging setup
│   │       └── errors.py            # Error definitions
│   ├── tests/
│   │   ├── unit/
│   │   │   ├── test_album_service.py
│   │   │   ├── test_photo_service.py
│   │   │   └── test_image_processor.py
│   │   ├── integration/
│   │   │   ├── test_import_flow.py
│   │   │   └── test_album_reorganize.py
│   │   └── contract/
│   │       └── test_api_contracts.py
│   ├── requirements.txt
│   └── pytest.ini
│
├── frontend/
│   ├── src/
│   │   ├── index.html               # Entry HTML
│   │   ├── main.js                  # App initialization
│   │   ├── styles/
│   │   │   ├── main.css            # Global styles
│   │   │   ├── layout.css          # Grid/flex layouts
│   │   │   ├── tiles.css           # Tile grid styling
│   │   │   └── drag-drop.css       # Drag-drop visual feedback
│   │   ├── components/
│   │   │   ├── album-list.js       # Main album view
│   │   │   ├── album-tile.js       # Individual album card
│   │   │   ├── photo-grid.js       # Photo tile grid within album
│   │   │   ├── lightbox.js         # Photo detail view
│   │   │   └── import-modal.js     # Photo import dialog
│   │   ├── services/
│   │   │   ├── api-client.js       # HTTP client for backend
│   │   │   ├── drag-drop.js        # Drag-drop logic
│   │   │   └── thumbnail-loader.js # Lazy-load & virtual scroll
│   │   └── utils/
│   │       ├── logger.js           # Client-side logging
│   │       └── error-handler.js    # Error UI rendering
│   ├── tests/
│   │   ├── unit/
│   │   │   ├── photo-grid.test.js
│   │   │   └── drag-drop.test.js
│   │   └── integration/
│   │       └── album-flow.test.js
│   ├── vite.config.js
│   ├── package.json
│   └── vitest.config.js
│
└── docker-compose.yml (optional, for consistent dev environment)
```

**Structure Decision**: Full-stack web application with separated backend (FastAPI/Python) and frontend (Vite/vanilla JS). Backend handles data logic, API endpoints, image processing, and database. Frontend handles UI rendering, user interactions (drag-drop, tile clicking), and client-side state management. Images stored on disk; metadata in SQLite. Shared via HTTP API running on localhost:8000 (backend) and served by Vite dev server (frontend).

---

## Phase 0 Research

### Research Tasks to Resolve Clarifications

#### 1. Vite Project Setup & Vanilla JS Patterns
- **Task**: Establish Vite project structure, ESLint config, vitest setup
- **Deliverable**: research.md section on Vite + vanilla JS best practices
- **Known**: No framework; use Web Components or plain DOM APIs for components
- **Questions**: Should components use Web Components, or modern DOM manipulation? How to structure state management without Redux/Zustand?
- **Outcome**: Decision on component design pattern (likely: simple DOM-centric approach with event listeners)

#### 2. FastAPI Async Photo Import with SQLite
- **Task**: Research FastAPI file upload handling, EXIF/metadata extraction, SQLite async operations
- **Deliverable**: research.md on multipart form handling, PIL image processing, piexif/exifread libraries
- **Known**: Need to extract date_taken from EXIF, generate thumbnails, handle large files efficiently
- **Questions**: How to handle concurrent imports? Should import be synchronous or background task?
- **Outcome**: Decision on import architecture (likely: sync for Phase 1, background tasks for Phase 2)

#### 3. Thumbnail Generation & Optimization
- **Task**: Research thumbnail generation (PIL), sizing strategies for responsive grid, lazy-loading implementation
- **Deliverable**: research.md on image resizing, caching strategy, CDN alternatives (local serving)
- **Known**: Thumbnails needed for tile grid; generated on first import
- **Questions**: Cache thumbnails on disk or regenerate? CDN/blob URLs or server-served?
- **Outcome**: Decision on caching (disk-based thumbnails with versioning)

#### 4. Drag-Drop Implementation
- **Task**: Research vanilla JS drag-drop APIs, performance considerations, mobile touch handling
- **Deliverable**: research.md on HTML5 dragstart/drop events, requestAnimationFrame, touch event mapping
- **Known**: Desktop drag-drop required; mobile deferred to Phase 2
- **Questions**: Use HTML5 native API or library like Sortable.js?
- **Outcome**: Decision to use native HTML5 API for Phase 1 (minimal deps)

#### 5. SQLite Schema & Relationships
- **Task**: Research SQLite for embedded database, indexing strategies, concurrent access handling
- **Deliverable**: research.md on schema design, query optimization, foreign keys
- **Known**: Single-user app; local access pattern
- **Questions**: WAL mode vs default locking? Connection pooling needed?
- **Outcome**: Standard SQLite with WAL mode, SQLAlchemy ORM for Python access

---

## Phase 1 Design

### Phase 1A: Data Model (data-model.md to be generated)

Key entities to define:
- **Album**: id, name, date_group_id, display_order, photo_count, thumbnail_path, created_at, modified_at
- **Photo**: id, album_id, filename, file_path, date_taken, date_imported, file_size, thumbnail_path, display_order
- **DateGroup**: id, year, month, display_order

### Phase 1B: API Contracts (contracts/ to be generated)

Endpoints to define:
- `GET /api/albums` - List albums grouped by date
- `POST /api/albums/{id}/reorder` - Update album display order
- `POST /api/import` - Multipart file upload for photos
- `GET /api/albums/{id}/photos` - List photos in album (paginated)
- `GET /api/photos/{id}` - Detail photo view
- `DELETE /api/photos/{id}` - Remove photo

### Phase 1C: Quickstart (quickstart.md to be generated)

Setup guide covering:
- Backend: Python virtual env, FastAPI server setup, SQLite init
- Frontend: Node.js setup, Vite dev server, connecting to backend
- Local development workflow

---

## Complexity Tracking

> **No constitutional violations identified. This section intentionally left blank.**

---

**Version**: 0.1.0-draft | **Status**: Ready for Phase 0 Research | **Next**: Generate research.md with clarification resolutions
