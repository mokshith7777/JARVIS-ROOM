# JARVIS ROOM — Multi-Language Full-Stack Studio (v2.0)

## Architecture

| Layer | Files | Purpose |
| :--- | :--- | :--- |
| **HTML5** | `index.html` | Lightweight 12.9 KB Vite entry shell |
| **CSS3 (Tokens)** | `src/styles/tokens.css`, `hud.css`, `modals.css` | Modular design tokens, glassmorphic HUD, modals |
| **GLSL (WebGL)** | `src/shaders/reactor.*.glsl`, `hologram.*.glsl`, `portal.*.glsl` | GPU plasma core, holographic scanlines, volumetric portal vortex |
| **TypeScript + Vite** | `src/config/`, `src/services/`, `src/shaders/`, `src/modules/` | Modular 3D dual-room studio, typed API client, external media streaming |
| **External Media** | `public/assets/intro-flight.mp4`, `mjolnir.jpg`, `arc-reactor-mark1.jpg` | Streamed assets (99.8% smaller initial HTML payload) |
| **Python FastAPI** | `backend/main.py` | Server-side UTR verification, live AI assistant chat, whiteboard & analytics |
| **SQLite + Firestore** | `backend/database.py`, `backend/firestore_sync.py` | Duplicate-proof UTR order log, persistent whiteboard, optional Firestore mirror |

## Quick Start

### 1. Frontend (Vite + TypeScript + GLSL)
```bash
npm install
npm run dev       # http://localhost:5173
npm run build     # Outputs production bundle to dist/
```

### 2. Backend (Python FastAPI + SQLite/Firestore)
```bash
cd backend
pip install -r requirements.txt
uvicorn backend.main:app --reload --port 8000
```
Optional environment variables (`.env.example`):
- `GEMINI_API_KEY` — enables live Gemini AI replies in the in-room JARVIS assistant.
- `FIREBASE_SERVICE_ACCOUNT_JSON` — mirrors UTR orders, whiteboard state, and analytics to Cloud Firestore.
- `VITE_API_BASE_URL` — point the Vite frontend to your deployed FastAPI URL (e.g., Render / Cloud Run); if unset, the frontend gracefully falls back to local mode on Firebase Hosting.

## Deploy to Firebase Hosting
Push this repository to `main` on `mokshith7777/JARVIS-ROOM` — `.github/workflows/firebase-hosting.yml` automatically runs `npm install`, `npm run build`, validates `dist/index.html` and all `/assets/` files, and deploys `dist/` to `https://jarvis-studio-mokshith.web.app/`.
