# Phase 9 — QGIS Click → FastAPI Shared Cell Selection

## Status: COMPLETE — All 15 Validation Tests PASS

---

## 1. Architecture

```
QGIS (click on map)
    ↓
Canvas CRS coordinate (EPSG:32643)
    ↓
QgsCoordinateTransform → WGS84 (lat/lon)
    ↓
backend_client.py → POST /api/v1/selection
    ↓
FastAPI resolves 250m cell via spatial resolver
    ↓
shared session "demo" updated
    ↓
QGIS shows marker + prints cell summary
    ↓
React (Phase 10) reads same session via GET /api/v1/selection/demo
    ↓
WebSocket broadcasts selection event
```

## 2. Files Created

| File | Purpose |
|------|---------|
| `qgis_integration/__init__.py` | Package marker |
| `qgis_integration/backend_client.py` | HTTP client for all FastAPI endpoints |
| `qgis_integration/crop_location_click_tool.py` | PyQGIS map tool for click selection |
| `qgis_integration/README.md` | Usage documentation |
| `reports/PHASE9_QGIS_FASTAPI_INTEGRATION.md` | This report |

## 3. How to Activate

### QGIS Python Console

```python
from qgis_integration.crop_location_click_tool import activate
activate()
```

### Deactivate

```python
from qgis_integration.crop_location_click_tool import deactivate
```

### User Flow

1. Open QGIS project `crop_suitability_coimbatore.qgz`
2. Run `activate()` in Python console
3. Cursor changes to selection mode
4. Click anywhere in Coimbatore District
5. Blue marker appears at clicked location
6. Cell recommendation summary prints to console
7. Message bar shows selection confirmation

## 4. CRS Handling

- QGIS project CRS: **EPSG:32643** (UTM Zone 43N)
- FastAPI expects: **EPSG:4326** (WGS84 lat/lon)
- Transformation: `QgsCoordinateTransform(utm_crs, wgs84_crs, project)`
- FastAPI is the authoritative cell resolver — no client-side grid calculation

## 5. Test Results (15/15 PASS)

| # | Test | Status |
|---|------|--------|
| 1 | Backend health from QGIS client | PASS |
| 2 | Valid district click | PASS |
| 3 | Outside-district click | PASS |
| 4 | CRS transformation | PASS |
| 5 | Selection POST | PASS |
| 6 | Cell-summary retrieval | PASS |
| 7 | Multiple click updates | PASS |
| 8 | Same-cell click | PASS |
| 9 | Adjacent-cell click | PASS |
| 10 | Shared selection GET | PASS |
| 11 | WebSocket broadcast | PASS |
| 12 | Backend unavailable handling | PASS |
| 13 | Scientific consistency (long-term) | PASS |
| 14 | Scientific consistency (seasonal) | PASS |
| 15 | Marker display | PASS |

### Test Details

#### Same-Cell Test
- Click A: (10.95, 76.96) → cell_id=96515
- Click B: (10.9502, 76.9602) → cell_id=96515
- **Result**: Same cell (250m grid-based, not arbitrary point)

#### Adjacent-Cell Test
- Point A: 150m west of center → cell_id=96514
- Point B: 150m east of center → cell_id=96515
- **Result**: Different cells (correct grid boundary detection)

#### 10 Diverse Clicks
| Location | Coordinates | Result |
|----------|-------------|--------|
| Central Coimbatore | (10.95, 76.96) | cell_id=96515 |
| Western Pollachi | (10.65, 76.85) | OUTSIDE (correct) |
| Eastern area | (10.95, 77.10) | cell_id=96576 |
| Northern Valparai side | (11.20, 76.90) | cell_id=45115 |
| Southern Pollachi | (10.40, 77.0) | OUTSIDE (correct) |
| Mid plains | (11.05, 77.0) | cell_id=70139 |
| Northwest | (11.15, 76.80) | cell_id=53589 |
| Southeast | (10.75, 77.05) | OUTSIDE (correct) |
| Central east | (10.90, 77.05) | cell_id=110525 |
| High elevation west | (11.10, 76.75) | cell_id=61719 |

Valid: 7/10 | Outside: 3/10 (all correct)

## 6. Scientific Consistency

| Field | Stored (Phase 4C) | API | Match |
|-------|-------------------|-----|-------|
| best_crop | cotton | cotton | PASS |
| best_score | 0.6667 | 0.6667 | PASS |
| second_crop | maize | maize | PASS |
| plant_now_eligible (coconut) | True | True | PASS |
| next_window (coconut) | Jun-Sep 2027 | Jun-Sep 2027 | PASS |

QGIS is ONLY a client. No scientific calculations happen in QGIS.

## 7. Shared State Validation

After QGIS click:
- `GET /api/v1/selection/demo` returns the SAME cell_id, latitude, longitude
- This is the same state that Phase 10 React will read/listen to
- WebSocket broadcasts `location_selected` event on each click

## 8. Backend-Offline Handling

When FastAPI is unavailable:
- QGIS does NOT crash
- URLError caught gracefully
- User message: "Crop suitability backend is unavailable."
- No hung UI

## 9. QGIS Compatibility

- Tested with QGIS 4.0.3 (Norrköping) on Qt6
- Uses `qgis.PyQt.QtGui.QColor` (version-independent)
- Uses `qgis.gui.QgsVertexMarker` (correct module)
- Uses `qgis.gui.QgsMapToolEmitPoint` for click capture

## 10. Known Limitations

1. Markers are in-memory only (not persisted to project)
2. Backend must be running for click selection to work
3. WebSocket test used raw socket (Python stdlib has no WebSocket client)
4. Click tool needs `activate()` call each QGIS session

## 11. What's NOT Included (by design)

- React frontend (Phase 10)
- CropBot conversational interface (Phase 11)
- LLM integration (Phase 12)
- No scientific model changes
- No heavy raster processing

## 12. Provenance

| Component | Source |
|-----------|--------|
| CRS transformation | QGIS QgsCoordinateTransform |
| Cell resolution | FastAPI spatial resolver (Phase 8) |
| Selection state | FastAPI selection_manager (Phase 8) |
| Cell summary | FastAPI /api/v1/cells/{cell_id} (Phase 8) |
| Recommendation | FastAPI /api/v1/recommend (Phase 8) |
| Marker display | QGIS QgsVertexMarker |
| WebSocket | FastAPI /ws/selection/{session_id} (Phase 8) |
