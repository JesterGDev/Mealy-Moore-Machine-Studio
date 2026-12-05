# Mealy/Moore Machine Studio — Frontend

**Owner:** Rubab Naz

React + TypeScript + Vite graphical frontend for designing, simulating, transforming, generating code from, and testing Mealy and Moore finite-state machines.

## Folder Structure

- `src/pages/` — Top-level application views (currently `LandingPage.tsx`).
- `src/components/` — Reusable UI and React Flow (`@xyflow/react`) canvas components (`FsmCanvasPreview.tsx`).
- `src/services/` — HTTP client (`api.ts`) communicating with the FastAPI backend.
- `src/types/` — Shared TypeScript interfaces (`fsm.ts`) matching `docs/fsm-json-schema.md` and `docs/api-contract.md`.

## Setup

From this `frontend/` directory:

```bash
cp .env.example .env
npm install
```

## Run Development Server

```bash
npm run dev
```

Vite starts on `http://localhost:5173`. Ensure the FastAPI backend is running on `http://127.0.0.1:8000` (or update `VITE_API_BASE_URL` in `.env`).

## Type-Check and Production Build

```bash
npm run build
```
