# Tasks: Photo Album Organization

**Input**: Design documents from `/specs/1-photo-albums/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/ ✅
**Status**: Ready for implementation (Phase 2)

**Tech Stack**: 
- **Frontend**: Vite (build), Vanilla JS/HTML/CSS (no framework)
- **Backend**: FastAPI (Python 3.11+), SQLAlchemy ORM, SQLite
- **Testing**: Vitest (frontend), pytest+pytest-asyncio (backend)
- **Project Structure**: Monorepo with `/backend` and `/frontend` separation

---

## Format: `[ID] [P?] [Story?] Description with file path`

- **[P]**: Mark if parallelizable (different files, no dependencies on incomplete tasks)
- **[Story]**: Which user story this serves (US1, US2, US3, US4) - REQUIRED for user story tasks
- **File paths**: Exact location for implementation

---

## Phase 1: Setup & Project Initialization

**Purpose**: Create project structure and configure build/test tools

- [X] T001 Create backend project structure per plan.md in `backend/src/`, `backend/tests/`
- [X] T002 Create frontend project structure per plan.md in `frontend/src/`, `frontend/tests/`
- [X] T003 [P] Create `backend/requirements.txt` with FastAPI, SQLAlchemy, Pillow, piexif, python-multipart, pytest-asyncio
- [X] T004 [P] Create `backend/pytest.ini` with asyncio integration configuration
- [X] T005 [P] Create `frontend/package.json` with Vite, vitest, ESLint dependencies
- [X] T006 [P] Create `frontend/vite.config.js` with dev server on localhost:5173
- [X] T007 [P] Create `frontend/vitest.config.js` with test environment configuration
- [X] T008 Create `backend/src/config.py` with database URL, image storage path, CORS settings
- [X] T009 [P] Setup `.gitignore` for Python (`__pycache__`, `.venv`, `*.db`) and Node (`node_modules/`, `dist/`)

---

## Phase 2: Foundational Infrastructure (BLOCKING - Must Complete Before User Stories)

**Purpose**: Database schema, core models, and API infrastructure that ALL user stories depend on

**⚠️ CRITICAL**: All tasks in this phase MUST complete before any user story implementation begins

### Backend Infrastructure

- [X] T010 [P] Implement database initialization in `backend/src/main.py` (SQLite connection, SQLAlchemy setup, auto-migrations)
- [X] T011 [P] Create `backend/src/models/date_group.py` with DateGroup ORM model (id, year, month, display_order) per data-model.md
- [X] T012 [P] Create `backend/src/models/album.py` with Album ORM model (id, date_group_id, name, display_order, photo_count, thumbnail_path) per data-model.md
- [X] T013 [P] Create `backend/src/models/photo.py` with Photo ORM model (id, album_id, filename, file_path, date_taken, date_imported, file_size, thumbnail_path, display_order) per data-model.md
- [X] T014 Create `backend/src/models/__init__.py` to export all models
- [X] T015 [P] Create Pydantic schemas in `backend/src/schemas/album.py` (AlbumResponse, AlbumReorderRequest)
- [X] T016 [P] Create Pydantic schemas in `backend/src/schemas/photo.py` (PhotoResponse, PhotoDetailResponse, ImportResultItem, ImportResponse)
- [X] T017 [P] Create Pydantic schemas in `backend/src/schemas/date_group.py` (DateGroupResponse)
- [X] T018 Create `backend/src/utils/logger.py` with structured logging setup (request IDs, error context)
- [X] T019 Create `backend/src/utils/errors.py` with custom error classes (AlbumNotFound, PhotoNotFound, InvalidOrder, etc.)
- [X] T020 [P] Create FastAPI app instance in `backend/src/main.py` with dependency injection, error handlers, CORS middleware

### Frontend Infrastructure

- [X] T021 Create `frontend/src/index.html` with basic layout structure (header, main container, footer)
- [X] T022 Create `frontend/src/main.js` as application entry point with initialization
- [X] T023 [P] Create `frontend/src/styles/main.css` with global styles, color scheme, font setup
- [X] T024 [P] Create `frontend/src/styles/layout.css` with flexbox/grid utility classes
- [X] T025 Create `frontend/src/services/api-client.js` HTTP client for backend communication (baseURL=localhost:8000, error handling)
- [X] T026 Create `frontend/src/utils/error-handler.js` with error display utility (toast notifications or modal)
- [X] T027 Create `frontend/src/utils/logger.js` client-side logging with error reporting

**Checkpoint**: Database initialized, all models created, API infrastructure ready - Ready for Phase 3+ user story tasks

---

## Phase 3: User Story 4 - Add/Import Photos (Priority: P1)

**Goal**: Users can import photos from local file browser and automatically assign them to date-based albums

**Independent Test**: Can import a set of photos and verify they appear in correct albums with proper date extraction (EXIF fallback chain)

### Implementation for US4

- [X] T028 Create `backend/src/services/image_processor.py` with EXIF extraction and thumbnail generation (Pillow, piexif libraries) per research.md
- [X] T029 [P] Create `backend/src/services/date_group_service.py` with auto-creation logic (get_or_create_group_for_date in `backend/src/services/date_group_service.py`)
- [X] T030 [P] Create `backend/src/services/album_service.py` with album creation and lookup logic (get_or_create_album_for_date)
- [X] T031 Create `backend/src/services/photo_service.py` with photo record creation, file storage, and thumbnail linking (depends on T028, T029, T030)
- [X] T032 Create `backend/src/api/import.py` endpoint for POST /api/import with multipart form handling per import-api.md contract
- [X] T033 [P] Add error handling in `backend/src/api/import.py` for unsupported formats, file size limits (100MB), too many files (limit 100)
- [X] T034 Create `frontend/src/components/import-modal.js` file input component with drag-drop support for photo selection
- [X] T035 [P] Create `frontend/src/styles/import-modal.css` with modal styling, drag-drop visual feedback
- [X] T036 Create `frontend/src/services/import-client.js` service for multipart file upload to /api/import endpoint
- [ ] T037 Create test for import API in `backend/tests/integration/test_import_flow.py` (successful import, EXIF parsing, album creation)
- [ ] T038 [P] Create unit tests for `backend/tests/unit/test_image_processor.py` (EXIF extraction, thumbnail generation, fallback chain)

**Checkpoint**: Photos can be imported and stored with proper date extraction and album assignment. Albums visible in database.

---

## Phase 4: User Story 1 - Browse Photos in Album Tiles (Priority: P1)

**Goal**: Users can view albums on main page, open an album, and see all photos as tiles in responsive grid

**Independent Test**: Open the application, verify albums display grouped by date, click an album, verify photos display as tiles without UI blocking

### Implementation for US1

- [X] T039 [P] Create `backend/src/services/album_service.py` method get_all_albums_grouped_by_date() for GET /api/albums response (includes DateGroup + Albums with display_order)
- [X] T040 [P] Create `backend/src/services/photo_service.py` method get_photos_by_album() with pagination (limit, offset) for tile loading
- [X] T041 Create `backend/src/api/albums.py` endpoint for GET /api/albums per album-api.md contract (returns grouped structure with meta)
- [X] T042 Create `backend/src/api/photos.py` endpoint for GET /api/albums/{album_id}/photos with pagination per photo-api.md contract
- [X] T043 [P] Create `backend/src/api/photos.py` endpoint for GET /api/photos/{photo_id} detail view (lightbox) with preview_path and download_path
- [X] T044 [P] Create `backend/src/api/photos.py` static file serving for /thumbnails/{photo_id}.jpg, /previews/{photo_id}_preview.jpg, /photos/{photo_id}.jpg per photo-api.md
- [ ] T045 Create tests for GET /api/albums in `backend/tests/integration/test_album_listing.py` (grouping, ordering, metadata)
- [ ] T046 [P] Create tests for GET /api/albums/{id}/photos pagination in `backend/tests/integration/test_photo_listing.py` (limit/offset validation)
- [X] T047 Create `frontend/src/components/album-list.js` main view component that fetches and displays DateGroups with albums
- [X] T048 [P] Create `frontend/src/components/album-tile.js` individual album card showing name, photo_count, thumbnail
- [X] T049 [P] Create `frontend/src/styles/tiles.css` responsive grid layout (320px-2560px from spec SC-007)
- [X] T050 Create `frontend/src/components/photo-grid.js` grid display for photos within album with lazy-loading and virtual scrolling
- [X] T051 Create `frontend/src/services/thumbnail-loader.js` lazy-load service for thumbnail pagination + virtual scroll support
- [X] T052 Create `frontend/src/components/lightbox.js` detail view when user clicks a photo tile
- [X] T053 Create `frontend/src/styles/lightbox.css` lightbox styling and image display
- [ ] T054 Create integration test in `frontend/tests/integration/test_album_flow.js` (fetch albums, open album, load photos)
- [ ] T055 [P] Create unit tests in `frontend/tests/unit/test_photo-grid.js` (render tiles, handle pagination)

**Checkpoint**: Photo browsing fully functional. Users can see imported albums and click to browse photos. UI responsive and non-blocking. MVP ready.

---

## Phase 5: User Story 3 - Auto-Group Albums by Date (Priority: P2)

**Goal**: Albums automatically group by year/month; users see date headers and can identify photos by timeframe

**Independent Test**: Import photos from different dates, verify they appear under correct month/year headers without user interaction

### Implementation for US3

- [ ] T056 Verify `backend/src/services/date_group_service.py` auto-creates groups (completed in Phase 3 T029, should already work)
- [ ] T057 Update `backend/src/api/albums.py` GET /api/albums to sort DateGroups by display_order, ensuring newest first (or as configured)
- [ ] T058 Create `frontend/src/components/date-group-header.js` component to display "February 2026" header with album count
- [ ] T059 Create `frontend/src/styles/date-groups.css` with header styling (typography, spacing, collapsible support for Phase 2)
- [ ] T060 Update `frontend/src/components/album-list.js` to render date headers and group albums visually
- [ ] T061 Create test in `backend/tests/integration/test_date_grouping.py` (verify albums grouped correctly, headers present)
- [ ] T062 Update `frontend/tests/integration/test_album_flow.js` to verify date headers display

**Checkpoint**: Date-based organization complete. Albums visible under month/year headers.

---

## Phase 6: User Story 2 - Drag and Drop to Reorganize Albums (Priority: P2)

**Goal**: Users can drag albums to new positions; reordering persists and is reflected in display

**Independent Test**: Drag an album to a new position, release, verify album stays in new location; refresh page and verify persistence

### Implementation for US2

- [ ] T063 [P] Create `backend/src/services/album_service.py` method reorder_album(album_id, new_display_order) that adjusts display_order for affected albums
- [ ] T064 [P] Create `backend/src/api/albums.py` endpoint POST /api/albums/{album_id}/reorder per album-api.md contract
- [ ] T065 Create tests for POST /api/albums/{id}/reorder in `backend/tests/integration/test_album_reorganize.py` (valid reorder, invalid position, concurrent reorders)
- [ ] T066 Create `frontend/src/services/drag-drop.js` with native HTML5 drag API implementation (dragstart, dragover, drop events)
- [ ] T067 Create `frontend/src/styles/drag-drop.css` with drag visual feedback (highlight, shadow, cursor changes)
- [ ] T068 Update `frontend/src/components/album-tile.js` to add draggable attribute and drag event listeners
- [ ] T069 Update `frontend/src/components/album-list.js` to handle drop events and call reorder API
- [ ] T070 Add visual feedback during drag in `frontend/src/components/album-list.js` (reorder preview, drop target highlighting)
- [ ] T071 Update `frontend/src/components/album-list.js` to persist reorder via POST /api/albums/{id}/reorder
- [ ] T072 Create unit test in `frontend/tests/unit/test_drag-drop.js` (drag event handling, reorder state)
- [ ] T073 Create integration test in `frontend/tests/integration/test_drag_drop_flow.js` (drag album, verify API call, verify persistence after refresh)

**Checkpoint**: Full drag-and-drop reordering functional. Album order persists across sessions.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Code quality, documentation, performance, and final validation

- [ ] T074 [P] Update `backend/src/utils/logger.py` to add request timing and performance metrics logging
- [ ] T075 [P] Add performance monitoring to `frontend/src/services/api-client.js` (track response times, log slow requests)
- [ ] T076 Setup database migration system in `backend/src/config.py` for future schema changes (alembic or manual DDL tracking)
- [ ] T077 Create `backend/tests/unit/test_models.py` with model relationship and constraint validation tests
- [ ] T078 [P] Add accessibility attributes to all `frontend/src/components/` (ARIA labels, keyboard navigation, color contrast per WCAG 2.1 AA)
- [ ] T079 Add error recovery to `frontend/src/utils/error-handler.js` (retry logic, user-friendly messages)
- [ ] T080 Create comprehensive README.md with quickstart.md references, architecture overview, file structure
- [ ] T081 [P] Validate all API error responses match contract specs (status codes, error formats)
- [ ] T082 Create `backend/tests/contract/test_api_contracts.py` to validate response schemas match album-api.md, photo-api.md, import-api.md
- [ ] T083 Run full test suite: `backend/tests/` and `frontend/tests/` - ensure 100% pass (or 80%+ coverage if deferred)
- [ ] T084 Performance audit: verify SC-001 (100 photos <1sec), SC-002 (drag <200ms), SC-005 (50+ albums smooth)
- [ ] T085 [P] Cross-browser testing on Chrome, Firefox, Safari (if available)
- [ ] T086 Validate spec compliance: run through all acceptance scenarios from spec.md manually or via E2E tests
- [ ] T087 Documentation cleanup: update comments, docstrings, and API docs
- [ ] T088 Git cleanup: squash commits, write detailed commit messages per feature

**Checkpoint**: Production-ready. All features implemented, tested, documented. Ready for deployment.

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1: Setup (START)
    ↓
Phase 2: Foundational (BLOCKS all user stories - MUST complete)
    ↓
Phases 3-6: User Stories (can run in parallel or sequentially)
    ↓
Phase 7: Polish & Validation (END)
```

### User Story Dependencies

- **US4 (Import)**: Depends only on Phase 2 foundational. Can run in parallel with US1.
- **US1 (Browse)**: Depends only on Phase 2 foundational. Can run in parallel with US4 (but US4 results in data to browse).
- **US3 (Date Group)**: Depends only on Phase 2 foundational. Can run in parallel with US1/US4.
- **US2 (Drag-Drop)**: Depends only on Phase 2 foundational. Can run in parallel with all others.

**Recommended Sequence**:
1. **Phase 1**: Setup (1 developer, 1-2 hours)
2. **Phase 2**: Foundational (1-2 developers, 2-3 hours) - GATE for user stories
3. **Phase 3+6**: Parallel execution
   - Developer A: US4 (Import) + US1 (Browse) sequentially
   - Developer B: US3 (Date Groups) + US2 (Drag-Drop) in parallel
4. **Phase 7**: Polish (joint effort, 1-2 hours)

### Within Each User Story

- Backend tests MUST be written and FAIL before backend implementation (TDD per constitution.md)
- Models → Services → API endpoints → Tests
- Frontend components built after API endpoints available
- Frontend tests after components

### Parallel Opportunities

**Phase 1**: All [P] tasks (T003-T007, T009) run in parallel
**Phase 2**: All model tasks (T011-T013, T015-T017) run in parallel; then services; then API setup

**Phase 3-6**: 
- US4 models (T028-T031) vs US1 services (T039-T040) can parallel
- Within US4: frontend components (T034, T036) run during backend API implementation
- Within US1: frontend components (T047-T053) can all be done in parallel once API contracts finalized

**Example Parallel Task Sets**:
```
# Right after Phase 2 complete, can launch:
[Group A] T028, T029, T030  (US4 backend services)
[Group B] T034, T035, T036  (US4 frontend components)
[Group C] T039, T040        (US1 backend services)
[Group D] T047, T048, T049  (US1 frontend components)
```

---

## Parallel Example: User Story 4 (Import)

```bash
# Backend service layer (all independent):
T028: EXIF image processor           (2-3 hours)
T029: DateGroup service              (~30 min)
T030: Album service                  (~30 min)

# Frontend components (can start once T032 API finalized):
T034: Import modal component         (~1 hour)
T036: Multipart upload service       (~1 hour)

# Both run concurrently:
T031: Photo service integration      (depends on T028-T030)
T032: Import API endpoint            (depends on T031)
T033: Error handling in API          (depends on T032)
T037-T038: Tests                     (as each component completes)
```

---

## Implementation Strategy

### MVP First (User Stories 1 + 4 Only)

1. ✅ Complete Phase 1: Setup (~1-2 hours)
2. ✅ Complete Phase 2: Foundational (~2-3 hours) - CRITICAL GATE
3. ✅ Complete Phase 3: User Story 4 (Import) (~4-5 hours)
4. ✅ Complete Phase 4: User Story 1 (Browse) (~5-6 hours)
5. **STOP and VALIDATE**: Import photos, browse them, verify responsiveness and performance per SC-001-005
6. **DEPLOY MVP**: Users can import and browse photos
7. **DEMO/FEEDBACK**: Get user feedback on core functionality

**MVP Timeline**: ~12-15 hours for core functionality

### Incremental Delivery (Full Feature)

1. MVP (Phase 1-4) → Deploy
2. Add Phase 5 (Date Grouping) → Deploy (~2-3 hours)
3. Add Phase 6 (Drag-Drop) → Deploy (~3-4 hours)
4. Phase 7 (Polish) → Final release (~1-2 hours)

**Total Timeline**: ~20-25 hours for complete feature

---

## Validation Checkpoints

### Phase 2 Completion Checklist
- [ ] All 3 ORM models created and relationships verified
- [ ] FastAPI app starts without errors
- [ ] Database initializes and schema appears in SQLite
- [ ] All Pydantic schemas import successfully

### Phase 3 Completion Checklist (US4 Import)
- [ ] Import endpoint accepts multipart form with files
- [ ] EXIF extraction works (or falls back to import date)
- [ ] Photos stored on disk with correct paths
- [ ] Thumbnails generated (200x200px)
- [ ] Albums auto-created by date
- [ ] Photos appear in database linked to albums
- [ ] Test: `pytest backend/tests/integration/test_import_flow.py` passes

### Phase 4 Completion Checklist (US1 Browse)
- [ ] GET /api/albums returns grouped structure
- [ ] Albums sorted by display_order within DateGroup
- [ ] GET /api/albums/{id}/photos returns paginated results
- [ ] Thumbnail files serve correctly (HTTP 200)
- [ ] Frontend displays grid of albums
- [ ] Click album opens photo grid
- [ ] Scroll photo grid loads more photos (virtual scroll)
- [ ] SC-001 verified: 100 photos load in <1 second
- [ ] SC-003 verified: Album view loads in <1 second
- [ ] Test: `npm test -- album_flow.test.js` passes

### Phase 5 Completion Checklist (US3 Date Groups)
- [ ] Albums appear under month/year headers
- [ ] Headers generated from DateGroup year/month
- [ ] Multiple date groups handled correctly
- [ ] Test: `pytest backend/tests/integration/test_date_grouping.py` passes

### Phase 6 Completion Checklist (US2 Drag-Drop)
- [ ] Album draggable with visual feedback (highlight/shadow)
- [ ] Drop target preview shows (gap in list)
- [ ] Drop reorders album and persists to database
- [ ] Page refresh maintains new order
- [ ] SC-002 verified: Drag-drop completes in <200ms
- [ ] Test: `npm test -- drag_drop_flow.test.js` passes

### Phase 7 Final Validation
- [ ] All tests pass: `pytest backend/` && `npm test frontend/`
- [ ] All acceptance scenarios from spec.md verified manually
- [ ] All 8 success criteria (SC-001 through SC-008) validated
- [ ] Performance metrics logged and acceptable
- [ ] Accessibility audit passed (WCAG 2.1 AA)
- [ ] Git history clean with semantic commits

---

## Notes

- [P] = parallelizable (different files, no blocking dependencies)
- [Story] = which user story this task serves (US1-US4)
- File paths are exact; follow them precisely
- Each task should be independently testable
- Commit after each task or logical group (keep commits focused)
- Use test-driven development (TDD): write failing tests first
- If you encounter blockers in a task, document and escalate - don't skip
- Tasks are ordered within phases for dependency flow, but [P] tasks can reorder
- Code review checklist: constitutional compliance (principle I-V), test coverage >80%, docs updated

---

**Version**: 1.0.0 | **Status**: Ready for Implementation | **Last Updated**: 2026-02-27
