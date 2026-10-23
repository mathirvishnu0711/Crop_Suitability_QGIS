"""
Phase 4A: Click-Location Suitability Engine
============================================
Internal Python module for querying crop suitability at a
specific location. Accepts cell_id or (x, y) coordinate.

NOT a web service. NOT FastAPI. Pure internal Python logic.
"""
import json, os, sys
import numpy as np
import pandas as pd
import rasterio
from rasterio.transform import rowcol

sys.stdout.reconfigure(encoding="utf-8")
PROJ = r"C:\Users\mathi\Documents\Default Project\crop_suitability_coimbatore"

CROPS = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]
LEGEND = {"maize": 1, "groundnut": 2, "cotton": 3,
          "sorghum": 4, "rice": 5, "coconut": 6}
LEGEND_INV = {v: k for k, v in LEGEND.items()}

class SuitabilityEngine:
    """Query crop suitability at any valid location in Coimbatore."""

    def __init__(self):
        self._loaded = False

    def load(self):
        """Pre-load all data. Call once before querying."""
        # Grid metadata
        with rasterio.open(f"{PROJ}/data/processed/grid/analysis_grid_template_250m.tif") as src:
            self._grid_profile = src.profile
            self._grid_transform = src.transform
            self._grid_crs = src.crs
            self._H = src.height
            self._W = src.width

        # Features parquet
        self._df = pd.read_parquet(f"{PROJ}/data/processed/features/spatial_features_250m.parquet")
        self._cell_ids = self._df["cell_id"].values

        # Knowledge base
        with open(f"{PROJ}/data/knowledge/crop_requirements.json", "r", encoding="utf-8") as f:
            kb_raw = json.load(f)
        self._kb = {}
        for r in kb_raw:
            self._kb.setdefault(r["crop"], {})[r["parameter"]] = r

        # Pre-compute suitability rasters (district cells only)
        self._scores = {}
        self._components = {}
        self._rankings = None

        self._loaded = True
        print(f"SuitabilityEngine loaded: {len(self._df)} cells, {len(CROPS)} crops")

    def _ensure_loaded(self):
        if not self._loaded:
            self.load()

    def _find_row_by_cellid(self, cell_id):
        """Find row index for a cell_id."""
        idx = np.searchsorted(self._cell_ids, cell_id)
        if idx < len(self._cell_ids) and self._cell_ids[idx] == cell_id:
            return int(idx)
        # Fallback: linear search
        matches = np.where(self._cell_ids == cell_id)[0]
        if len(matches) > 0:
            return int(matches[0])
        return None

    def _find_row_by_xy(self, x, y):
        """Find nearest cell to (x_utm, y_utm) coordinate."""
        self._ensure_loaded()
        x_utm = self._df["x_utm"].values
        y_utm = self._df["y_utm"].values
        dist2 = (x_utm - x)**2 + (y_utm - y)**2
        nearest = np.argmin(dist2)
        return int(nearest)

    def _trapezoidal_score(self, value, om, ox, am, ax):
        """Single-value trapezoidal score."""
        if np.isnan(value):
            return np.nan
        if om <= value <= ox:
            return 1.0
        if am <= value < om:
            return (value - am) / (om - am) if om > am else 0.0
        if ox < value <= ax:
            return (ax - value) / (ax - ox) if ax > ox else 0.0
        return 0.0

    def _compute_components(self, row_data):
        """Compute all component scores for a single cell."""
        self._ensure_loaded()

        ph = float(row_data.get("soil_ph", np.nan))
        if ph < 0: ph = np.nan
        sand = float(row_data.get("soil_sand", np.nan))
        if sand < 0: sand = np.nan
        clay = float(row_data.get("soil_clay", np.nan))
        if clay < 0: clay = np.nan
        slope = float(row_data.get("slope_mean", np.nan))
        rain_annual = float(row_data.get("rainfall_annual_mean", np.nan))
        elev = float(row_data.get("elevation_mean", np.nan))

        components = {}
        for crop in CROPS:
            req = self._kb[crop]
            comp = {}

            # pH
            ph_r = req["soil_ph"]
            comp["ph"] = self._trapezoidal_score(ph,
                ph_r["optimal_min"], ph_r["optimal_max"],
                ph_r["acceptable_min"], ph_r["acceptable_max"])

            # Rainfall
            rf_r = req["rainfall_annual"]
            comp["rainfall"] = self._trapezoidal_score(rain_annual,
                rf_r["optimal_min"], rf_r["optimal_max"],
                rf_r["acceptable_min"], rf_r["acceptable_max"])

            # Soil texture (average of sand + clay scores)
            s_r = req.get("soil_sand", {})
            c_r = req.get("soil_clay", {})
            s_score = self._trapezoidal_score(sand,
                s_r.get("optimal_min", 30), s_r.get("optimal_max", 60),
                s_r.get("acceptable_min", 10), s_r.get("acceptable_max", 80))
            c_score = self._trapezoidal_score(clay,
                c_r.get("optimal_min", 15), c_r.get("optimal_max", 35),
                c_r.get("acceptable_min", 5), c_r.get("acceptable_max", 55))
            tex_vals = [v for v in [s_score, c_score] if not np.isnan(v)]
            comp["texture"] = np.mean(tex_vals) if tex_vals else np.nan

            # Slope
            sl_r = req["slope"]
            comp["slope"] = self._trapezoidal_score(slope,
                sl_r["optimal_min"], sl_r["optimal_max"],
                sl_r["acceptable_min"], sl_r["acceptable_max"])

            # Equal-weight composite
            vals = [comp[k] for k in ["ph", "rainfall", "texture", "slope"]]
            valid_vals = [v for v in vals if not np.isnan(v)]
            comp["composite"] = np.mean(valid_vals) if valid_vals else np.nan
            comp["evidence_completeness"] = len(valid_vals) / 4.0

            components[crop] = comp

        return {
            "environmental": {
                "soil_ph": ph,
                "soil_sand": sand,
                "soil_clay": clay,
                "slope_degrees": slope,
                "rainfall_mm": rain_annual,
                "elevation_m": elev,
                "temperature": "NOT SPATIALLY AVAILABLE"
            },
            "components": components
        }

    def query_by_cell_id(self, cell_id):
        """Query suitability at a grid cell by cell_id."""
        self._ensure_loaded()
        row = self._find_row_by_cellid(cell_id)
        if row is None:
            return {"error": f"cell_id {cell_id} not found in district"}
        return self._query_by_row(row)

    def query_by_xy(self, x, y):
        """Query suitability at nearest cell to (x_utm, y_utm)."""
        self._ensure_loaded()
        row = self._find_row_by_xy(x, y)
        return self._query_by_row(row)

    def _query_by_row(self, row):
        """Core query implementation."""
        self._ensure_loaded()
        row_data = self._df.iloc[row].to_dict()
        result = self._compute_components(row_data)

        # Rank crops
        ranked = sorted(
            [(c, result["components"][c]["composite"]) for c in CROPS],
            key=lambda x: -x[1] if not np.isnan(x[1]) else float("-inf")
        )
        result["cell_id"] = int(self._cell_ids[row])
        result["x_utm"] = float(row_data["x_utm"])
        result["y_utm"] = float(row_data["y_utm"])

        result["top_crops"] = []
        for i, (crop, score) in enumerate(ranked[:3]):
            result["top_crops"].append({
                "rank": i + 1,
                "crop": crop,
                "score": round(score, 4),
                "components": {
                    k: round(result["components"][crop][k], 4)
                    for k in ["ph", "rainfall", "texture", "slope"]
                },
                "evidence_completeness": round(
                    result["components"][crop]["evidence_completeness"], 2)
            })

        # Best crop summary
        if ranked and not np.isnan(ranked[0][1]):
            result["best_crop"] = ranked[0][0]
            result["best_score"] = round(ranked[0][1], 4)
        else:
            result["best_crop"] = None
            result["best_score"] = None

        # Overall evidence completeness (across all crops, 4/6 components)
        result["evidence_completeness"] = round(4.0 / 6.0, 3)

        return result


# ─── MODULE-LEVEL CONVENIENCE ───────────────────────────────────
_engine = None

def get_engine():
    global _engine
    if _engine is None:
        _engine = SuitabilityEngine()
        _engine.load()
    return _engine

def query_location(cell_id=None, x=None, y=None):
    """
    Convenience function.
    Pass cell_id OR (x, y) in UTM EPSG:32643.
    Returns dict with best_crop, top_crops, components, environmental.
    """
    eng = get_engine()
    if cell_id is not None:
        return eng.query_by_cell_id(cell_id)
    elif x is not None and y is not None:
        return eng.query_by_xy(x, y)
    else:
        return {"error": "Provide cell_id or (x, y) coordinates"}


# ─── CLI DEMO ───────────────────────────────────────────────────
if __name__ == "__main__":
    print("Phase 4A Click-Location Engine Demo")
    print("=" * 60)

    eng = get_engine()

    # Query a few sample locations using actual cell_ids from the dataset
    sample_indices = [0, 1000, 10000, 30000, 50000, 70000]
    sample_cell_ids = [int(eng._cell_ids[i]) for i in sample_indices]
    for cid in sample_cell_ids:
        try:
            result = eng.query_by_cell_id(cid)
            if "error" in result:
                print(f"\nCell ID {cid}: {result['error']}")
                continue
            print(f"\nCell ID: {result['cell_id']}")
            print(f"  Location: x={result['x_utm']:.0f}, y={result['y_utm']:.0f}")
            env = result["environmental"]
            print(f"  Environmental: pH={env['soil_ph']:.1f}, "
                  f"sand={env['soil_sand']:.0f}%, clay={env['soil_clay']:.0f}%, "
                  f"slope={env['slope_degrees']:.1f}deg, "
                  f"rain={env['rainfall_mm']:.0f}mm/yr")
            print(f"  Best crop: {result['best_crop']} ({result['best_score']:.4f})")
            for tc in result["top_crops"]:
                print(f"  #{tc['rank']} {tc['crop']}: {tc['score']:.4f} "
                      f"(ph={tc['components']['ph']:.2f}, "
                      f"rf={tc['components']['rainfall']:.2f}, "
                      f"tex={tc['components']['texture']:.2f}, "
                      f"slope={tc['components']['slope']:.2f})")
        except Exception as e:
            print(f"  Error for cell {cid}: {e}")

    print("\n" + "=" * 60)
    print("Engine ready for Phase 4B integration.")
