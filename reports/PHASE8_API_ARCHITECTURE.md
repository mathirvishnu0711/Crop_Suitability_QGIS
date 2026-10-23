# Phase 8 — Shared FastAPI Spatial Decision Backend

## Status: COMPLETE — 60/60 Tests PASS

---

## 1. Architecture Overview

```
backend/
├── app/
│   ├── main.py                          # FastAPI entry point, CORS, exception handler
│   ├── core/
│   │   ├── config.py                    # Paths, CROPS list, resolution constants
│   │   ├── data_loader.py               # Singleton data loader + spatial resolver
│   │   ├── scoring.py                   # Phase 4A+ scoring functions (piecewise_score, etc.)
│   │   └── selection_manager.py         # Session-based selection state + WebSocket listeners
│   ├── schemas/
│   │   └── schemas.py                   # Pydantic request/response models
│   ├── services/
│   │   ├── recommendation_service.py    # Long-term, seasonal, plant-now, explain, compare, improvements
│   │   └── what_if_service.py           # What-if scenario engine
│   └── api/
│       ├── health.py                    # GET /api/v1/health
│       ├── location.py                  # POST /api/v1/location/resolve
│       ├── cell_summary.py              # GET /api/v1/cells/{cell_id}
│       ├── recommendation.py            # POST /api/v1/recommend
│       ├── explainability.py            # POST /api/v1/explain
│       ├── what_if.py                   # POST /api/v1/what-if, /compare-crops, /improvements
│       ├── selection.py                 # POST/GET /api/v1/selection
│       └── websocket_selection.py       # WS /ws/selection/{session_id}
└── tests/
    └── test_api.py                      # 60 automated tests
```

## 2. Endpoints (11 total)

| Method | Path | Purpose |
|--------|------|---------|
| GET | `/api/v1/health` | Server status + data readiness |
| POST | `/api/v1/location/resolve` | lat/lon or UTM → cell_id |
| GET | `/api/v1/cells/{cell_id}` | Master cell summary (all phases) |
| POST | `/api/v1/recommend` | Full recommendation (long-term + seasonal + plant-now) |
| POST | `/api/v1/explain` | Component scores + best-crop explanation / maize SHAP |
| POST | `/api/v1/what-if` | Environmental scenario evaluation |
| POST | `/api/v1/compare-crops` | Side-by-side crop comparison |
| POST | `/api/v1/improvements` | Actionable improvement recommendations |
| POST | `/api/v1/selection` | Set shared selection |
| GET | `/api/v1/selection/{session_id}` | Get shared selection |
| WS | `/ws/selection/{session_id}` | Real-time selection broadcast |

## 3. Key Design Decisions

### 3.1 Spatial Resolver
- Uses `pyproj.Transformer` (EPSG:4326 → EPSG:32643) for coordinate conversion
- Then rasterio grid transform to map UTM → flat grid index → cell_id
- Does NOT snap outside points; returns None if outside district

### 3.2 Data Loading
- Singleton pattern: all parquet/raster data loaded once at startup (~0.4s)
- ~300MB in memory (75,327 cells × ~300 columns across DataFrames)
- Temperature scores pre-extracted from GeoTIFF rasters

### 3.3 NaN Handling
- All float values pass through `_safe_float()` → None for NaN/Inf
- Ensures JSON compliance for all responses

### 3.4 CORS
- Allows `localhost:3000` and `localhost:5173` (React/Vite dev servers)

## 4. Test Results

```
60/60 PASSED, 0 FAILED
Average response time: 20ms
Fastest: 1ms (cached location resolve)
Slowest: 57ms (first health check with data load)
```

### Test Categories
| # | Category | Tests | Status |
|---|----------|-------|--------|
| 1 | Health | 3 | PASS |
| 2-5 | Location resolve (valid, outside, direct cell_id, roundtrip) | 8 | PASS |
| 6 | Cell summary (9 sub-checks) | 10 | PASS |
| 7-9 | Recommendation + seasonal + plant-now | 9 | PASS |
| 10 | Crop comparison | 4 | PASS |
| 11 | What-if scenario | 5 | PASS |
| 12 | Improvements | 4 | PASS |
| 13-14 | Explainability + maize ML | 5 | PASS |
| 15 | September planting windows | 3 | PASS |
| 16-17 | Selection + WebSocket | 5 | PASS |
| 18-20 | Error handling (invalid crop, malformed coord, bad scenario) | 4 | PASS |

## 5. Bugs Fixed During Testing

1. **`np.notna` AttributeError** — numpy has no `notna`; replaced with `pd.notna` in recommendation_service and cell_summary
2. **`second_crop_score` KeyError** — `get_long_term` returns `second_score`, not `second_crop_score`
3. **NaN in JSON** — FastAPI rejects `float('nan')`; added `_safe_float()` to sanitize all outputs
4. **Latitude/longitude columns contain UTM values** — `df_feat["latitude"]` is actually UTM Y; real lat/lon computed via `pyproj.Transformer`
5. **Transformer creation order** — `transformer_to_geog` used before creation in `load_all()`; moved creation before lat/lon computation
6. **Duplicate transformer creation** — Removed redundant second creation at end of `load_all()`

## 6. Performance

| Metric | Value |
|--------|-------|
| Data load time | ~0.4s |
| Average API response | 20ms |
| Memory footprint | ~300MB |
| Startup time | ~10s (includes data load) |

## 7. Usage

```bash
# Start server
python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000

# Test health
curl http://127.0.0.1:8000/api/v1/health

# Resolve coordinates
curl -X POST http://127.0.0.1:8000/api/v1/location/resolve \
  -H "Content-Type: application/json" \
  -d '{"latitude": 10.95, "longitude": 76.96}'

# Get recommendation
curl -X POST http://127.0.0.1:8000/api/v1/recommend \
  -H "Content-Type: application/json" \
  -d '{"cell_id": 455}'

# What-if scenario
curl -X POST http://127.0.0.1:8000/api/v1/what-if \
  -H "Content-Type: application/json" \
  -d '{"cell_id": 455, "crop": "maize", "overrides": {"soil_ph": 6.5}}'
```

## 8. What's NOT Included (by design)

- QGIS click integration (Phase 9)
- React frontend (Phase 10)
- CropBot conversational interface (Phase 11)
- LLM integration (Phase 12)

## 9. Provenance

| Component | Source |
|-----------|--------|
| Long-term scores | Phase 4A+ (rule-based) + Phase 4C (decision integration) |
| Seasonal scores | Phase 5/5B (seasonal engine + plant-now windows) |
| Component explanations | Phase 6 (local explanation engine) |
| What-if scenarios | Phase 7 (what-if analysis engine) |
| Improvement recommendations | Phase 7 (improvement-potential engine) |
| Maize ML evidence | Phase 4B (experimental, NOT fused with agronomic scores) |
