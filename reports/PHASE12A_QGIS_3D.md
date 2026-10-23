# Phase 12A — QGIS 3D Crop Suitability Visualization

## Status

| Item | Status |
|------|--------|
| Persistent selected-cell layer | PASS |
| Click tool update | PASS |
| CRS transform | PASS |
| Single-feature update | PASS |
| Existing FastAPI flow preserved | PASS |

## 1. Persistent Selected-Cell Layer

### GeoPackage

- **Path:** `data/processed/visualization/selected_cell.gpkg`
- **Layer name:** `selected_cell`
- **Driver:** GPKG
- **CRS:** EPSG:32643 (WGS 84 / UTM zone 43N)
- **Geometry:** Point

### Fields

| Field | Type | Description |
|-------|------|-------------|
| `cell_id` | integer | Linear cell index in the 250m grid |
| `latitude` | real | WGS84 latitude |
| `longitude` | real | WGS84 longitude |
| `top_crop` | string | Long-term recommended crop name |
| `top_score` | real | Long-term suitability score (0-1) |

### Behavior

The layer is updated on every valid QGIS click:

- All existing features are deleted
- One new feature is inserted with the current click data
- The geometry is in EPSG:32643 (UTM coordinates)
- Latitude/longitude are stored as WGS84 attributes

## 2. Click Tool Update

### File

`qgis_integration/crop_location_click_tool.py`

### Changes from Phase 9

1. Added `_resolve_gpkg_path()` — resolves the GeoPackage absolute path
2. Added `_ensure_gpkg_layer()` — loads or creates the GeoPackage in QGIS
3. Added `_apply_gpkg_style()` — red star marker + cell_id label
4. Added `_update_gpkg_feature()` — single-feature update (delete all, insert one)
5. Added `_CANVAS_GPKG_LAYER_ATTR` — canvas attribute for the GPKG layer
6. Modified `CropLocationClickTool._handle_click()` — after printing summary, updates GeoPackage
7. Modified `activate()` — ensures GeoPackage layer is loaded on activation

### Flow (unchanged)

```
QGIS click
    → canvasReleaseEvent()
    → transform to WGS84
    → POST /api/v1/selection
    → GET /api/v1/cells/{cell_id}
    → POST /api/v1/recommend
    → show marker
    → print summary
    → update GeoPackage  ← NEW
    → WebSocket → React  ← unchanged
```

## 3. CRS Transform

The click tool performs two CRS transforms:

1. **Canvas CRS → EPSG:4326** — for the FastAPI selection API
2. **Canvas CRS → EPSG:32643** — for the GeoPackage geometry

If the canvas is already in EPSG:32643 or EPSG:4326, the transform is skipped for that step.

### Verification

```
UTM (710125, 1139375) → WGS84 (10.301481, 76.918735)
API cell 137526: lat=10.301481, lon=76.918735, utm=(710125, 1139375)
CRS transform verification PASSED
```

## 4. Styling

### Marker

- Shape: star
- Color: red (255, 0, 0)
- Size: 6
- Outline: white, 0.7 width

### Labels

- Expression: `'Cell ' || cell_id || '\n' || top_crop`
- Font size: 9
- Text color: white
- Buffer: black, 1.5 pixels

## 5. 3D Compatibility

The GeoPackage layer is in EPSG:32643 with Point geometry. When loaded in a QGIS 3D Map View:

- The point will be rendered at the terrain surface
- The star marker is visible in both 2D and 3D
- Labels render above the terrain in 3D view

## 6. Known Limitations

- The GeoPackage stores exactly one feature at a time
- Previous click data is lost when a new click is made
- The GeoPackage is created on first activation of the click tool
- Label rendering in 3D depends on QGIS version

## 7. Files

| File | Purpose |
|------|---------|
| `data/processed/visualization/selected_cell.gpkg` | Persistent selected-cell layer |
| `qgis_integration/crop_location_click_tool.py` | Click tool with GeoPackage support |
| `reports/PHASE12A_QGIS_3D.md` | This documentation |
