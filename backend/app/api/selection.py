"""Phase 8 — Selection state endpoint."""
from fastapi import APIRouter, HTTPException
from backend.app.schemas.schemas import SelectionRequest, SelectionResponse
from backend.app.core import data_loader
from backend.app.core.selection_manager import set_selection, get_selection

router = APIRouter()


@router.post("/api/v1/selection", response_model=SelectionResponse)
def post_selection(req: SelectionRequest):
    if not data_loader.is_ready():
        raise HTTPException(status_code=503, detail="Data not loaded")

    if req.cell_id is not None:
        idx = data_loader.get_cell_index(req.cell_id)
        if idx is None:
            raise HTTPException(status_code=404, detail=f"Cell {req.cell_id} not found")
        d = data_loader.get("df_feat").iloc[idx]
        lat = float(data_loader.get("lat_real")[idx])
        lon = float(data_loader.get("lon_real")[idx])
    elif req.latitude is not None and req.longitude is not None:
        cell_id = data_loader.resolve_latlon_to_cell(req.latitude, req.longitude)
        if cell_id is None:
            raise HTTPException(status_code=404, detail="Coordinates outside Coimbatore District")
        idx = data_loader.get_cell_index(cell_id)
        d = data_loader.get("df_feat").iloc[idx]
        lat = float(data_loader.get("lat_real")[idx])
        lon = float(data_loader.get("lon_real")[idx])
        req.cell_id = cell_id
    else:
        raise HTTPException(status_code=400, detail="Provide cell_id or latitude+longitude")

    set_selection(req.session_id, req.cell_id, lat, lon)
    sel = get_selection(req.session_id)
    return SelectionResponse(**sel)


@router.get("/api/v1/selection/{session_id}", response_model=SelectionResponse)
def get_sel(session_id: str):
    sel = get_selection(session_id)
    if sel is None:
        raise HTTPException(status_code=404, detail=f"No selection for session {session_id}")
    return SelectionResponse(**sel)
