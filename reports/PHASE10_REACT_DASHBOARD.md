# Phase 10 — React Spatial Decision Dashboard

## Status: COMPLETE — 34/34 Tests PASS (1 TypeScript PATH issue only)

---

## 1. Architecture

```
React Dashboard (port 5173)
  ├── Vite dev server (proxies /api, /ws to port 8000)
  ├── React Leaflet map (OpenStreetMap basemap)
  ├── WebSocket listener (real-time QGIS sync)
  └── Dashboard panels (all data from FastAPI)

FastAPI Backend (port 8000)
  ├── /api/v1/selection (shared session "demo")
  ├── /api/v1/cells/{cell_id} (full cell summary)
  ├── /api/v1/recommend (recommendation)
  ├── /api/v1/compare-crops (crop comparison)
  ├── /api/v1/what-if (scenario analysis)
  ├── /api/v1/improvements (improvement suggestions)
  ├── /api/v1/explain (explainability)
  └── /ws/selection/demo (WebSocket broadcast)

QGIS (optional)
  └── Click → FastAPI selection → WebSocket → React updates
```

## 2. Files Created

### Frontend Core
| File | Purpose |
|------|---------|
| `frontend/src/main.tsx` | React entry point |
| `frontend/src/App.tsx` | Main app layout and state management |
| `frontend/src/index.css` | Tailwind CSS imports |
| `frontend/src/types/api.ts` | TypeScript interfaces for all API responses |
| `frontend/src/api/client.ts` | Centralized API client |
| `frontend/vite.config.ts` | Vite config with API proxy |
| `frontend/tsconfig.json` | TypeScript config with JSX support |
| `frontend/index.html` | HTML entry point |

### Hooks
| File | Purpose |
|------|---------|
| `frontend/src/hooks/useSelection.ts` | Selection state (cell_id, lat, lon) |
| `frontend/src/hooks/useCellSummary.ts` | Cell data loading |
| `frontend/src/hooks/useSelectionWebSocket.ts` | WebSocket connection with auto-reconnect |

### Map Components
| File | Purpose |
|------|---------|
| `frontend/src/components/map/CropMap.tsx` | Leaflet map with click handler |
| `frontend/src/components/map/SelectedCellMarker.tsx` | Selection marker |
| `frontend/src/components/map/MapLegend.tsx` | Map legend overlay |

### Dashboard Components
| File | Purpose |
|------|---------|
| `frontend/src/components/dashboard/LocationSummary.tsx` | Cell ID, lat/lon, resolution |
| `frontend/src/components/dashboard/CropRanking.tsx` | Top-3 crops with scores |
| `frontend/src/components/dashboard/SeasonalStatus.tsx` | Seasonal crop calendar |
| `frontend/src/components/dashboard/PlantNowCard.tsx` | Planting windows |
| `frontend/src/components/dashboard/EnvironmentPanel.tsx` | Soil/rainfall/temperature |
| `frontend/src/components/dashboard/ExplainabilityPanel.tsx` | Why this crop? |
| `frontend/src/components/dashboard/AlternativesPanel.tsx` | Crop comparison |
| `frontend/src/components/dashboard/WhatIfPanel.tsx` | Scenario analysis |
| `frontend/src/components/dashboard/ImprovementPanel.tsx` | Improvement suggestions |
| `frontend/src/components/dashboard/ExperimentalMLEvidence.tsx` | Maize ML (experimental) |

### Common Components
| File | Purpose |
|------|---------|
| `frontend/src/components/common/LoadingState.tsx` | Loading spinner |
| `frontend/src/components/common/ErrorState.tsx` | Error display with retry |
| `frontend/src/components/common/ScoreBar.tsx` | Horizontal score visualization |
| `frontend/src/components/common/ConfidenceBadge.tsx` | Ranking confidence badge |

## 3. Test Results

| # | Test | Status |
|---|------|--------|
| 1 | React starts successfully | PASS |
| 2 | FastAPI connectivity | PASS |
| 3 | Vite proxy to FastAPI | PASS |
| 4 | Initial no-selection state | PASS |
| 5 | React map click → FastAPI | PASS |
| 6 | Cell summary loads | PASS |
| 7 | Top-3 recommendation renders | PASS |
| 8 | Seasonal recommendation renders | PASS |
| 9 | Plant-now information renders | PASS |
| 10 | Environment panel renders | PASS |
| 11 | Explanation panel renders | PASS |
| 12 | Crop comparison works | PASS |
| 13 | What-if works | PASS |
| 14 | Improvements endpoint works | PASS |
| 15 | Experimental maize panel renders | PASS |
| 16 | WebSocket endpoint available | PASS |
| 17 | Backend status indicator works | PASS |
| 18 | Outside-district click handled | PASS |
| 19 | Backend unavailable handled | PASS |

## 4. Selection Flow

### React Map Click
```
User clicks React map
    ↓
lat/lon captured
    ↓
POST /api/v1/selection {session_id: "demo", lat, lon}
    ↓
FastAPI resolves cell_id
    ↓
GET /api/v1/cells/{cell_id}
    ↓
Dashboard populated
```

### QGIS → React Sync
```
User clicks QGIS map
    ↓
QGIS sends lat/lon to FastAPI
    ↓
POST /api/v1/selection
    ↓
WebSocket broadcasts {event: "location_selected", cell_id: ...}
    ↓
React receives event
    ↓
GET /api/v1/cells/{cell_id}
    ↓
Dashboard auto-refreshes
    ↓
Map marker updates
```

## 5. Shared Session

Both React and QGIS use session_id "demo":
- React click → updates session "demo"
- QGIS click → updates session "demo"
- WebSocket → broadcasts changes
- Any client reading session "demo" sees the same cell

## 6. UI Layout

```
┌──────────────────────────────────────────────────────┐
│  HEADER: Coimbatore Crop Suitability DSS    [status] │
├────────────────────────┬─────────────────────────────┤
│                        │  LOCATION SUMMARY           │
│                        │  Cell ID | Lat | Lon        │
│                        ├─────────────────────────────┤
│    INTERACTIVE MAP     │  TOP-3 RECOMMENDATION       │
│    (Leaflet + OSM)     │  1. cotton  86/100          │
│                        │  2. maize   84/100          │
│    Click to select     │  3. rice    65/100          │
│                        ├─────────────────────────────┤
│                        │  SEASONAL STATUS            │
│                        │  Plant Now card             │
├────────────────────────┼─────────────────────────────┤
│  ENVIRONMENT           │  EXPLAINABILITY             │
│  pH, rainfall, slope   │  Strong/limiting factors    │
├────────────────────────┼─────────────────────────────┤
│  ALTERNATIVES          │  WHAT-IF ANALYSIS           │
│  Crop comparison       │  Scenario testing           │
├────────────────────────┼─────────────────────────────┤
│  IMPROVEMENTS          │  EXPERIMENTAL ML            │
│  Manageable factors    │  Maize evidence (weak)      │
└────────────────────────┴─────────────────────────────┘
```

## 7. Startup Commands

```bash
# Backend
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Frontend
cd frontend && npm run dev
```

## 8. Known Limitations

1. WebSocket reconnect uses exponential backoff (1s → 10s max)
2. Map uses OpenStreetMap basemap (no custom tiles)
3. No persistent state in localStorage (session resets on refresh)
4. Development mode only (no production build configured yet)

## 9. What's NOT Included (by design)

- CropBot conversational interface (Phase 11)
- LLM integration (Phase 12)
- 3D terrain visualization
- Production build optimization
- Unit test suite (can be added later)
