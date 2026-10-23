# Crop Suitability Decision Dashboard

React + TypeScript + Vite dashboard for the Coimbatore Crop Suitability Prediction system.

## Quick Start

```bash
# 1. Start FastAPI backend (from project root)
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# 2. Start React frontend
cd frontend
npm run dev
```

Dashboard: http://localhost:5173

## Features

- **Interactive map** — Click anywhere in Coimbatore to select a 250m cell
- **Crop recommendation** — Top-3 crops with suitability scores
- **Seasonal status** — Planting windows and climate evidence
- **Environment panel** — Soil, rainfall, temperature data
- **Explainability** — Why this crop? Strong/limiting factors
- **Crop comparison** — Compare any two crops side-by-side
- **What-if analysis** — Hypothetical environmental scenarios
- **Improvement suggestions** — Actionable factors to improve suitability
- **QGIS sync** — WebSocket auto-updates when you click in QGIS

## Architecture

```
React (port 5173)
  ↓ WebSocket / HTTP
FastAPI (port 8000)
  ↓
Scientific models (Phases 4A-7)
```

## API Proxy

Vite proxies `/api` and `/ws` to `http://127.0.0.1:8000` so no CORS issues in development.

## QGIS Integration

1. Open `crop_suitability_coimbatore.qgz` in QGIS
2. Run in QGIS Python console:
   ```python
   from qgis_integration.crop_location_click_tool import activate
   activate()
   ```
3. Click anywhere on the QGIS map
4. React dashboard updates automatically via WebSocket

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | FastAPI backend URL |

## Tech Stack

- React 19 + TypeScript
- Vite 8
- React Leaflet + Leaflet
- Tailwind CSS 4
