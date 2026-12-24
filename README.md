# SmartMall (Semester 1 Prototype)

AI-Powered Product Finder and Indoor Mall Navigation Platform (BITS Pilani M.Tech Dissertation Project).

## Project Structure

- `backend/` - FastAPI REST services, SQLAlchemy models (PostgreSQL-compatible with SQLite fallback), NetworkX Dijkstra routing engine, demonstration mall seeder, and pytest suite.
- `frontend/` - React + Vite customer web/mobile interface with product/store search, QR checkpoint selector, step-by-step directions, and 2D floor-map route visualization.
- `docker-compose.yml` - PostgreSQL 16 database service.
- `REPORT.md` - Detailed Semester 1 progress report and Semester 2 roadmap (structured for presentation slides).

## Deploying to Vercel (No Backend Needed for Live Demo)

The frontend includes an in-browser engine (`frontend/src/localEngine.js`) that mirrors the FastAPI search and Dijkstra routing logic. When deployed to Vercel, the app works immediately from a single URL without running Python or PostgreSQL:

1. Push this repository to GitHub.
2. Import the repository on **Vercel** (`vercel.com`).
3. Leave the root settings as-is (`vercel.json` at the repo root automatically builds `frontend/` and outputs `frontend/dist`).
4. Click **Deploy** and open the live URL in any browser (including restricted corporate laptops).

## Running Locally (Full-Stack)

### 1. Backend
```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```
API docs will be available at `http://127.0.0.1:8000/docs`.

### 2. Frontend
```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:5173` in your browser.

### 3. Running Tests
```powershell
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### 4. Optional: PostgreSQL via Docker
```powershell
docker compose up -d
$env:DATABASE_URL="postgresql://smartmall:smartmall_password@localhost:5432/smartmall_db"
```
