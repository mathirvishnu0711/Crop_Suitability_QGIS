# QGIS Integration — Phase 9

## Overview

Lightweight QGIS → FastAPI integration for the Crop Suitability Prediction system.
Click a point in QGIS → coordinates sent to FastAPI → cell resolved → shared session updated → recommendation displayed.

## How to Activate

### Option A: QGIS Python Console

```python
from qgis_integration.crop_location_click_tool import activate
activate()
```

### Option B: MCP execute_code

Use the QGIS MCP `execute_code` tool to run the activate script.

### Option C: QGIS Action/Button

Add a toolbar button or action that calls `activate()`.

## Files

| File | Purpose |
|------|---------|
| `backend_client.py` | HTTP client for all FastAPI endpoints |
| `crop_location_click_tool.py` | PyQGIS map tool for click selection |
| `__init__.py` | Package marker |

## Click Flow

```
User clicks point in QGIS
        ↓
QGIS captures canvas coordinate (may be EPSG:32643)
        ↓
QgsCoordinateTransform → WGS84 (lat/lon)
        ↓
POST /api/v1/selection {session_id: "demo", lat, lon}
        ↓
FastAPI resolves 250m cell
        ↓
QgsVertexMarker shown on map
        ↓
GET /api/v1/cells/{cell_id} → compact summary
        ↓
Printed to Python console + message bar
```

## Deactivate

```python
from qgis_integration.crop_location_click_tool import deactivate
deactivate()
```

## Requirements

- QGIS 3.x or 4.x with Python bindings
- FastAPI backend running at http://127.0.0.1:8000
- Project loaded: `crop_suitability_coimbatore.qgz`

## Testing

Test coordinates:
- **Western Coimbatore ( Pollachi side):** 10.65, 76.85
- **Central Coimbatore city:** 11.0, 76.96
- **Eastern area:** 10.95, 77.10
- **Northern (Valparai side):** 11.30, 76.90
- **Southern edge:** 10.40, 77.0
- **Outside district (Chennai):** 13.08, 80.27
