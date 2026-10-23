"""Phase 8 — What-if service. Reuses Phase 7 scenario engine."""
import math
import numpy as np
from backend.app.core.data_loader import get, get_cell_index
from backend.app.core.scoring import compute_crop_components, compute_agro_score

COMPONENT_KEYS = ["ph", "rainfall", "texture", "slope", "temperature"]
COMPONENT_NAMES = {"ph": "Soil pH", "rainfall": "Rainfall", "texture": "Soil Texture",
                   "slope": "Slope", "temperature": "Temperature"}


def _safe(v):
    if v is None:
        return None
    try:
        f = float(v)
        if math.isnan(f) or math.isinf(f):
            return None
        return f
    except (TypeError, ValueError):
        return None


def evaluate_what_if(cell_id, crop, overrides):
    idx = get_cell_index(cell_id)
    if idx is None:
        return None

    raw_vals = {
        "soil_ph": float(get("ph_raw")[idx]),
        "soil_sand": float(get("sand_raw")[idx]),
        "soil_clay": float(get("clay_raw")[idx]),
        "slope_mean": float(get("slope_raw")[idx]),
        "rainfall_annual_mean": float(get("rain_annual")[idx]),
    }

    orig_comps = compute_crop_components(crop, idx)
    orig_score = compute_agro_score(orig_comps)

    scenario_raw = dict(raw_vals)
    override_details = {}
    for key, val in overrides.items():
        if key == "soil_ph":
            override_details["soil_ph"] = {"original": raw_vals["soil_ph"], "scenario": float(val)}
            scenario_raw["soil_ph"] = float(val)
        elif key == "rainfall":
            override_details["rainfall_annual_mean"] = {"original": raw_vals["rainfall_annual_mean"], "scenario": float(val)}
            scenario_raw["rainfall_annual_mean"] = float(val)
        elif key == "slope":
            override_details["slope_mean"] = {"original": raw_vals["slope_mean"], "scenario": float(val)}
            scenario_raw["slope_mean"] = float(val)

    ts = get("temp_scores").get(crop)
    temp_score = float(ts[idx]) if ts is not None else np.nan

    def _compute_from_raw(raw, ts_val):
        kb = get("kb")
        req = kb[crop]
        from backend.app.core.scoring import piecewise_score, soil_texture_score
        c = {}
        ph_r = req["soil_ph"]
        c["ph"] = float(piecewise_score(raw["soil_ph"], ph_r["optimal_min"], ph_r["optimal_max"],
                                        ph_r["acceptable_min"], ph_r["acceptable_max"]))
        rf_r = req["rainfall_annual"]
        c["rainfall"] = float(piecewise_score(raw["rainfall_annual_mean"], rf_r["optimal_min"],
                                              rf_r["optimal_max"], rf_r["acceptable_min"], rf_r["acceptable_max"]))
        c["texture"] = float(soil_texture_score(raw["soil_sand"], raw["soil_clay"], req))
        sl_r = req["slope"]
        c["slope"] = float(piecewise_score(raw["slope_mean"], sl_r["optimal_min"], sl_r["optimal_max"],
                                           sl_r["acceptable_min"], sl_r["acceptable_max"]))
        c["temperature"] = ts_val
        return c

    scenario_comps = _compute_from_raw(scenario_raw, temp_score)
    scenario_score = compute_agro_score(scenario_comps)
    diff = scenario_score - orig_score

    changed, unchanged = [], []
    comp_changes = {}
    for ck in COMPONENT_KEYS:
        oc, sc = orig_comps[ck], scenario_comps[ck]
        delta = sc - oc
        comp_changes[COMPONENT_NAMES[ck]] = {"original": round(_safe(oc) or 0.0, 4), "scenario": round(_safe(sc) or 0.0, 4), "delta": round(_safe(delta) or 0.0, 4)}
        if abs(delta) > 0.0001:
            changed.append(COMPONENT_NAMES[ck])
        else:
            unchanged.append(COMPONENT_NAMES[ck])

    interp = (f"Hypothetical adjustment changes {crop} suitability by {diff:+.4f} "
              f"(from {orig_score:.4f} to {scenario_score:.4f}). "
              f"Changed: {', '.join(changed) if changed else 'none'}. "
              f"Unchanged: {', '.join(unchanged)}.")

    return {
        "cell_id": cell_id, "crop": crop, "overrides": overrides,
        "original": {"agronomic_score": round(_safe(orig_score) or 0.0, 4), "components": comp_changes},
        "scenario": {"agronomic_score": round(_safe(scenario_score) or 0.0, 4)},
        "difference": round(_safe(diff) or 0.0, 4),
        "changed_components": changed, "unchanged_components": unchanged,
        "interpretation": interp,
        "warning": "Hypothetical rule-based scenario, not predicted farm outcome.",
    }
