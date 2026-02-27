# Quickstart: Photo Album Organization Setup

**Feature**: Photo Album Organization (`1-photo-albums`)  
**Phase**: 1 Design  
**Updated**: 2026-02-27

This guide walks you through setting up the photo albums application for local development.

---

## Prerequisites

- **Python 3.11+** (with pip)
- **Node.js 18+** (with npm)
- **Git** (for version control)
- **400MB+ free disk space** (for dependencies + test images)

---

## Project Structure Overview

```
photo-albums-app/
├── backend/                    # Python/FastAPI backend
│   ├── src/
│   │   ├── main.py            # FastAPI app entry
│   │   ├── config.py          # Database & app config
│   │   ├── models/            # SQLAlchemy ORM models
│   │   ├── services/          # Business logic
│   │   ├── api/               # Endpoint routes
│   │   └── utils/
│   ├── tests/                 # Backend tests
│   ├── requirements.txt
│   └── README.md
│
├── frontend/                   # Vite/Vanilla JS frontend
│   ├── src/
│   │   ├── index.html
│   │   ├── main.js
│   │   ├── components/
│   │   ├── services/
│   │   └── styles/
│   ├── tests/
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
│
└── docker-compose.yml (optional)
```

---

## Backend Setup

### 1. Create Python Virtual Environment

```bash
cd backend
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate
# On Windows (PowerShell):
.\venv\Scripts\Activate.ps1
# On Windows (Command Prompt):
venv\Scripts\activate.bat
```

### 2. Install Dependencies

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Key dependencies** (in requirements.txt):
```
fastapi==0.104.1
uvicorn==0.24.0
sqlalchemy==2.0.23
aiosqlite==0.19.0
pillow==10.1.0
piexif==1.1.3
python-multipart==0.0.6
pytest==7.4.3
pytest-asyncio==0.21.1
```

### 3. Configure Database

```bash
# Database auto-initializes on first app startup
# but you can manually run schema setup:

python -c "from src.config import init_db; init_db()"
```

This creates:
- `photo_albums.db` (SQLite database in backend/)
- Database tables: date_groups, albums, photos

### 4. Start Backend Server

```bash
# Development mode (with auto-reload)
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Output:
# INFO:     Uvicorn running on http://0.0.0.0:8000
# INFO:     Application startup complete
```

**Verify backend is running**:
```bash
curl http://localhost:8000/api/albums
# Response: {"success": true, "data": [], "meta": {...}}
```

**API Documentation**:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

---

## Frontend Setup

### 1. Create Vite Project

```bash
cd frontend
npm install
```

This installs:
- Vite (build tool)
- Vitest (testing framework)
- ESLint (code linting)

### 2. Configure Backend URL

Edit `src/services/api-client.js`:

```javascript
const API_BASE = process.env.VITE_API_URL || 'http://localhost:8000/api';
```

Or set environment variable:
```bash
export VITE_API_URL=http://localhost:8000/api
```

### 3. Start Dev Server

```bash
npm run dev

# Output:
# ➜  Local:   http://localhost:5173/
# ➜  Press q to quit
```

Open browser: **http://localhost:5173**

---

## Running Both Servers

### Option 1: Two Terminal Windows

**Terminal 1 (Backend)**:
```bash
cd backend
source venv/bin/activate
uvicorn src.main:app --reload
```

**Terminal 2 (Frontend)**:
```bash
cd frontend
npm run dev
```

### Option 2: Background Processes

```bash
# Terminal 1: Start backend
cd backend && source venv/bin/activate && uvicorn src.main:app --reload &

# Terminal 2: Start frontend
cd frontend && npm run dev &

# Press Ctrl+C to stop both
```

### Option 3: Docker Compose (Optional)

```bash
# From project root
docker-compose up

# Starts both services:
# - Backend: http://localhost:8000
# - Frontend: http://localhost:5173
```

---

## First Run: Testing the App

### Sample Workflow

1. **Open app**: http://localhost:5173
   - Initially empty (no albums/photos)

2. **Import sample photos**:
   - Click "Import Photos" button
   - Select 2-3 JPEG/PNG images from your computer
   - Photos auto-organized by date

3. **View albums**:
   - Albums appear grouped by month (e.g., "February 2026")
   - Click album to open tile grid

4. **Browse photos**:
   - Canvas shows thumbnails in responsive grid
   - Click thumbnail to view full-size in lightbox

5. **Drag-drop albums** (desktop):
   - Drag album card to reorder
   - New order persists on browser refresh

---

## Backend Development Tasks

### Running Tests

```bash
cd backend

# Run all tests
pytest

# Run specific test file
pytest tests/unit/test_photo_service.py

# Run with coverage
pytest --cov=src tests/

# Watch mode (auto-rerun on change)
pytest-watch tests/
```

**Test structure**:
```
tests/
├── unit/
│   ├── test_photo_service.py    # Photo business logic
│   ├── test_album_service.py
│   └── test_image_processor.py  # EXIF, thumbnail generation
├── integration/
│   ├── test_import_flow.py      # End-to-end import
│   └── test_album_reorganize.py
└── contract/
    └── test_api_contracts.py    # API validation
```

### Linting & Formatting

```bash
# Check code style
flake8 src/ tests/

# Auto-format
black src/ tests/
isort src/ tests/
```

### Database Inspection

```bash
# Open SQLite CLI
sqlite3 photo_albums.db

# List tables
.tables

# View albums
SELECT * FROM albums;

# View photos in album
SELECT * FROM photos WHERE album_id = '...';

# Exit
.quit
```

---

## Frontend Development Tasks

### Running Tests

```bash
cd frontend

# Run all tests
npm test

# Run with watch mode
npm run test:watch

# Generate coverage report
npm run test:coverage
```

**Test files**:
```
tests/
├── unit/
│   ├── photo-grid.test.js       # Tile rendering
│   └── drag-drop.test.js        # Drag-drop logic
└── integration/
    └── album-flow.test.js       # Import → Grid flow
```

### Linting & Formatting

```bash
# Check code style
npm run lint

# Auto-fix formatting
npm run lint:fix

# Format code
npx prettier --write src/
```

### Building for Production

```bash
npm run build

# Output: dist/ directory with optimized bundle
# Size should be <200KB (gzipped)
```

---

## Common Issues & Solutions

### Backend Issues

**Issue**: `ModuleNotFoundError: No module named 'fastapi'`
- **Solution**: Ensure virtual environment activated and requirements installed
  ```bash
  source venv/bin/activate
  pip install -r requirements.txt
  ```

**Issue**: `Address already in use` on port 8000
- **Solution**: Either kill process or use different port
  ```bash
  uvicorn src.main:app --reload --port 8001
  ```

**Issue**: `sqlite3.OperationalError: database is locked`
- **Solution**: Multiple processes accessing DB; restart backend
  ```bash
  # Kill stale processes
  lsof -ti:8000 | xargs kill -9
  uvicorn src.main:app --reload
  ```

### Frontend Issues

**Issue**: `connect ECONNREFUSED 127.0.0.1:8000`
- **Solution**: Backend not running; start backend server first
  ```bash
  cd backend && uvicorn src.main:app --reload
  ```

**Issue**: `CORS error` when uploading files
- **Solution**: Backend CORS middleware not configured; update `src/main.py`:
  ```python
  from fastapi.middleware.cors import CORSMiddleware
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["http://localhost:5173"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )
  ```

**Issue**: Module not found errors
- **Solution**: Reinstall dependencies
  ```bash
  rm -rf node_modules package-lock.json
  npm install
  ```

---

## Environment Variables

### Backend (.env)

Create `backend/.env`:
```env
DATABASE_URL=sqlite:///./photo_albums.db
IMAGE_STORAGE_PATH=~/.photo-albums/images
LOG_LEVEL=INFO
CORS_ORIGINS=http://localhost:5173
```

### Frontend (.env.local)

Create `frontend/.env.local`:
```env
VITE_API_URL=http://localhost:8000/api
VITE_DEBUG=true
```

---

## Next Steps

### Phase 1 Completion Checklist

- [ ] Backend servers without errors
- [ ] Frontend loads without errors
- [ ] Can import 2-3 test photos
- [ ] Albums display correctly grouped by date
- [ ] Tile grid renders smoothly (50+ photos test)
- [ ] Thumbnail lazy-loading works
- [ ] Drag-drop reordering works
- [ ] Album order persists after refresh

### Phase 2 Planning

After Phase 1 is stable:
- Mobile touch support for drag-drop
- Photo reordering within albums
- Background import queue
- User preferences (grid size, sort order)
- Photo metadata editing (date, location)

---

## Useful Commands Quick Reference

| Command | Effect |
|---------|--------|
| `cd backend && source venv/bin/activate` | Activate Python venv |
| `uvicorn src.main:app --reload` | Start backend server (port 8000) |
| `pytest` | Run all backend tests |
| `cd frontend && npm run dev` | Start frontend dev server (port 5173) |
| `npm test` | Run frontend tests |
| `sqlite3 photo_albums.db` | Open database CLI |
| `curl http://localhost:8000/api/albums` | Test API endpoint |
| `npm run build` | Build frontend for production |

---

## Documentation Links

- **API Contracts**: See `specs/1-photo-albums/contracts/` for endpoint details
- **Data Model**: See `specs/1-photo-albums/data-model.md` for schema
- **Research**: See `specs/1-photo-albums/research.md` for technology decisions
- **Feature Spec**: See `specs/1-photo-albums/spec.md` for requirements

---

## Need Help?

1. Check **Common Issues** section above
2. Review **Backend/Frontend Development Tasks** sections
3. Consult API documentation: http://localhost:8000/docs
4. Check application logs (stderr/stdout in terminals)
5. Review test files for usage examples

---

**Status**: ✅ Ready for implementation. Happy coding!
