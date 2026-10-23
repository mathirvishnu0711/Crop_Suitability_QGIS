"""Phase 8 — Location resolution endpoint."""
from fastapi import APIRouter, HTTPException
from backend.app.schemas.schemas import LocationRequest, LocationResponse
from backend.app.core import data_loader

router = APIRouter()


@router.post("/api/v1/location/resolve", response_model=LocationResponse)
def resolve_location(req: LocationRequest):
    if data_loader.is_ready() is False:
        raise HTTPException(status_code=503, detail="Data not loaded")

    if req.cell_id is not None:
        idx = data_loader.get_cell_index(req.cell_id)
        if idx is None:
            raise HTTPException(status_code=404, detail=f"Cell {req.cell_id} not found")
        d = data_loader.get("df_feat").iloc[idx]
        return LocationResponse(
            cell_id=int(req.cell_id), latitude=float(data_loader.get("lat_real")[idx]),
            longitude=float(data_loader.get("lon_real")[idx]), x_utm=float(d["x_utm"]),
            y_utm=float(d["y_utm"]), inside_study_area=True,
            valid_environmental_cell=True, grid_resolution_m=250,
        )

    if req.latitude is not None and req.longitude is not None:
        cell_id = data_loader.resolve_latlon_to_cell(req.latitude, req.longitude)
        if cell_id is None:
            raise HTTPException(status_code=404,
                                detail="Coordinates outside Coimbatore District or invalid grid cell")
        idx = data_loader.get_cell_index(cell_id)
        d = data_loader.get("df_feat").iloc[idx]
        return LocationResponse(
            cell_id=cell_id, latitude=float(data_loader.get("lat_real")[idx]),
            longitude=float(data_loader.get("lon_real")[idx]), x_utm=float(d["x_utm"]),
            y_utm=float(d["y_utm"]), inside_study_area=True,
            valid_environmental_cell=True, grid_resolution_m=250,
        )

    if req.x is not None and req.y is not None:
        cell_id = data_loader.resolve_xy_to_cell(req.x, req.y)
        if cell_id is None:
            raise HTTPException(status_code=404,
                                detail="UTM coordinates outside Coimbatore District or invalid grid cell")
        idx = data_loader.get_cell_index(cell_id)
        d = data_loader.get("df_feat").iloc[idx]
        return LocationResponse(
            cell_id=cell_id, latitude=float(data_loader.get("lat_real")[idx]),
            longitude=float(data_loader.get("lon_real")[idx]), x_utm=float(d["x_utm"]),
            y_utm=float(d["y_utm"]), inside_study_area=True,
            valid_environmental_cell=True, grid_resolution_m=250,
        )

    raise HTTPException(status_code=400, detail="Provide cell_id, latitude+longitude, or x+y")
