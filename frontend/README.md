# Mealy/Moore Machine Studio — Frontend

**Owner:** Rubab Naz

React + TypeScript + Vite + React Flow (`@xyflow/react`) graphical FSM editor and operations console.

## Structure

- `src/App.tsx` — Header (`New`, `Open JSON`, `Save JSON`) and 3-column layout (editor, canvas, operations).
- `src/components/Editor.tsx` — Machine metadata, alphabets (`Inputs`, `Outputs`), `States`, and `Transitions` editor.
- `src/components/Canvas.tsx` — Interactive `@xyflow/react` state diagram (drag states, draw transitions, Mealy/Moore labels).
- `src/components/Operations.tsx` — Validate, simulate, minimize, convert, compose, codegen, and conformance test generate/run UI.
- `src/services/api.ts` — HTTP client posting to `/api/*` (or `VITE_API_BASE_URL` if set).
- `src/services/machine.ts` — Sample machine, shared JSON parser/cleaner, auto-layout positioning, and download helper.
- `src/types/fsm.ts` — TypeScript types matching the shared FSM JSON v1 schema.

## Setup

From `frontend/`:

```bash
npm install
```

## Run Development Server

Start the FastAPI backend on port `8000` first (see `backend/README.md`), then run:

```bash
npm run dev
```

Vite runs at `http://localhost:5173` and proxies `/api/*` requests to `http://127.0.0.1:8000` (configured in `vite.config.ts`).

## Type-Check and Production Build

```bash
npm run build
```
