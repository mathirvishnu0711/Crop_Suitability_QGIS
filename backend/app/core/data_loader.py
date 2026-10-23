"""Phase 8 — Data loader. Loads all project data once on startup."""
import json, time, numpy as np, pandas as pd, rasterio
from pathlib import Path
from pyproj import Transformer
from backend.app.core.config import (
    FEATURES_PATH, RECOMMENDATIONS_PATH, SEASONAL_PATH, EXPLANATIONS_PATH,
    IMPROVEMENTS_PATH, GRID_PATH, MASK_PATH, KB_PATH, SUITABILITY_DIR,
    ML_EVIDENCE_PATH, TEMP_DIR, CROPS, COMPONENT_KEYS, CRS_UTM, CRS_GEOG,
)

_data = {}
_ready = False


def is_ready():
    return _ready


def get(key):
    return _data.get(key)


def load_all():
    global _ready
    t0 = time.time()
    print("[DataLoader] Loading project data...")

    with open(KB_PATH, "r", encoding="utf-8") as f:
        kb_raw = json.load(f)
    kb = {}
    for r in kb_raw:
        for k in ["optimal_min", "optimal_max", "acceptable_min", "acceptable_max"]:
            if k in r and r[k] is not None:
                r[k] = float(r[k])
        kb.setdefault(r["crop"], {})[r["parameter"]] = r
    _data["kb"] = kb

    _data["df_feat"] = pd.read_parquet(FEATURES_PATH)
    _data["cell_ids"] = _data["df_feat"]["cell_id"].values
    _data["N"] = len(_data["df_feat"])

    _data["rank_df"] = pd.read_parquet(RECOMMENDATIONS_PATH)
    _data["expl_df"] = pd.read_parquet(EXPLANATIONS_PATH)
    _data["seasonal_df"] = pd.read_parquet(SEASONAL_PATH)

    try:
        _data["improv_df"] = pd.read_parquet(IMPROVEMENTS_PATH)
    except Exception:
        _data["improv_df"] = None

    with rasterio.open(str(GRID_PATH)) as src:
        _data["grid_H"] = src.height
        _data["grid_W"] = src.width
        _data["grid_transform"] = src.transform
        _data["grid_crs"] = str(src.crs)
        _data["grid_profile"] = src.profile.copy()

    with rasterio.open(str(MASK_PATH)) as src:
        mask = src.read(1)
        _data["district_mask"] = mask
        _data["district_mask_flat"] = mask.ravel()
        _data["district_indices"] = np.where(mask.ravel() > 0)[0]

    df = _data["df_feat"]
    _data["ph_raw"] = df["soil_ph"].values.astype(float)
    _data["ph_raw"][np.abs(_data["ph_raw"]) > 9000] = np.nan
    _data["sand_raw"] = df["soil_sand"].values.astype(float)
    _data["sand_raw"][np.abs(_data["sand_raw"]) > 9000] = np.nan
    _data["clay_raw"] = df["soil_clay"].values.astype(float)
    _data["clay_raw"][np.abs(_data["clay_raw"]) > 9000] = np.nan
    _data["slope_raw"] = df["slope_mean"].values.astype(float)
    _data["rain_annual"] = df["rainfall_annual_mean"].values.astype(float)
    _data["nitrogen_raw"] = df["soil_nitrogen"].values.astype(float)
    _data["nitrogen_raw"][np.abs(_data["nitrogen_raw"]) > 9000] = np.nan
    _data["soc_raw"] = df["soil_soc"].values.astype(float)
    _data["soc_raw"][np.abs(_data["soc_raw"]) > 9000] = np.nan
    _data["cec_raw"] = df["soil_cec"].values.astype(float)
    _data["cec_raw"][np.abs(_data["cec_raw"]) > 9000] = np.nan
    _data["bulk_dens_raw"] = df["soil_bulk_density"].values.astype(float)
    _data["bulk_dens_raw"][np.abs(_data["bulk_dens_raw"]) > 9000] = np.nan
    _data["silt_raw"] = df["soil_silt"].values.astype(float)
    _data["silt_raw"][np.abs(_data["silt_raw"]) > 9000] = np.nan
    _data["elev_raw"] = df["elevation_mean"].values.astype(float)
    _data["xutm_raw"] = df["x_utm"].values.astype(float)
    _data["yutm_raw"] = df["y_utm"].values.astype(float)

    _data["transformer_to_utm"] = Transformer.from_crs(CRS_GEOG, CRS_UTM, always_xy=True)
    _data["transformer_to_geog"] = Transformer.from_crs(CRS_UTM, CRS_GEOG, always_xy=True)

    t_geog = _data["transformer_to_geog"]
    lons, lats = t_geog.transform(_data["xutm_raw"], _data["yutm_raw"])
    _data["lon_real"] = lons
    _data["lat_real"] = lats

    temp_scores = {}
    for crop in CROPS:
        for pattern in [f"temperature_score_{crop}_250m.tif", f"{crop}_temperature_score_250m.tif"]:
            fp = SUITABILITY_DIR / pattern
            if fp.exists():
                with rasterio.open(str(fp)) as src:
                    temp_scores[crop] = src.read(1).ravel()[_data["cell_ids"]]
                break
    _data["temp_scores"] = temp_scores

    try:
        with rasterio.open(str(ML_EVIDENCE_PATH)) as src:
            ml = src.read(1).ravel()
            _data["ml_evidence"] = ml[_data["cell_ids"]]
            _data["ml_evidence"][np.abs(_data["ml_evidence"]) > 9000] = np.nan
    except Exception:
        _data["ml_evidence"] = np.full(_data["N"], np.nan)

    _data["cell_id_to_idx"] = {}
    for i, cid in enumerate(_data["cell_ids"]):
        _data["cell_id_to_idx"][int(cid)] = i

    _ready = True
    elapsed = time.time() - t0
    print(f"[DataLoader] Loaded in {elapsed:.1f}s | {_data['N']} cells | {len(CROPS)} crops")


def get_cell_index(cell_id):
    return _data["cell_id_to_idx"].get(int(cell_id))


def resolve_xy_to_cell(x_utm, y_utm):
    """Resolve UTM coordinates to flat grid index."""
    transform = _data["grid_transform"]
    inv = ~transform
    col, row = inv * (x_utm, y_utm)
    row_i, col_i = int(round(row)), int(round(col))
    H, W = _data["grid_H"], _data["grid_W"]
    if row_i < 0 or row_i >= H or col_i < 0 or col_i >= W:
        return None
    flat = row_i * W + col_i
    if _data["district_mask_flat"][flat] <= 0:
        return None
    return flat


def resolve_latlon_to_cell(lat, lon):
    """Resolve lat/lon (EPSG:4326) to cell_id."""
    t = _data["transformer_to_utm"]
    x_utm, y_utm = t.transform(lon, lat)
    return resolve_xy_to_cell(x_utm, y_utm)
