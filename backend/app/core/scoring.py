"""Phase 8 — Scoring engine. Reuses Phase 4A+ rule functions."""
import numpy as np
from backend.app.core.data_loader import get


def piecewise_score(value, om, ox, am, ax):
    v = np.asarray(value, dtype=float)
    s = np.full_like(v, np.nan)
    inside_opt = (v >= om) & (v <= ox)
    s[inside_opt] = 1.0
    mb = (~inside_opt) & (v >= am) & (v < om)
    if om > am:
        s[mb] = (v[mb] - am) / (om - am)
    else:
        s[mb] = 0.0
    ma = (~inside_opt) & (v > ox) & (v <= ax)
    if ax > ox:
        s[ma] = (ax - v[ma]) / (ax - ox)
    else:
        s[ma] = 0.0
    s[(v < am) | (v > ax)] = 0.0
    s[np.isnan(v)] = np.nan
    return np.clip(s, 0.0, 1.0)


def soil_texture_score(sand, clay, req):
    s_r = req.get("soil_sand", {})
    c_r = req.get("soil_clay", {})
    s_score = piecewise_score(sand, s_r.get("optimal_min", 30), s_r.get("optimal_max", 60),
                              s_r.get("acceptable_min", 10), s_r.get("acceptable_max", 80))
    c_score = piecewise_score(clay, c_r.get("optimal_min", 15), c_r.get("optimal_max", 35),
                              c_r.get("acceptable_min", 5), c_r.get("acceptable_max", 55))
    return np.nanmean(np.stack([s_score, c_score], axis=0), axis=0)


def compute_crop_components(crop, idx, temp_score=None):
    kb = get("kb")
    req = kb[crop]
    comps = {}
    ph_r = req["soil_ph"]
    comps["ph"] = float(piecewise_score(get("ph_raw")[idx], ph_r["optimal_min"],
                                        ph_r["optimal_max"], ph_r["acceptable_min"], ph_r["acceptable_max"]))
    rf_r = req["rainfall_annual"]
    comps["rainfall"] = float(piecewise_score(get("rain_annual")[idx], rf_r["optimal_min"],
                                              rf_r["optimal_max"], rf_r["acceptable_min"], rf_r["acceptable_max"]))
    comps["texture"] = float(soil_texture_score(get("sand_raw")[idx], get("clay_raw")[idx], req))
    sl_r = req["slope"]
    comps["slope"] = float(piecewise_score(get("slope_raw")[idx], sl_r["optimal_min"],
                                           sl_r["optimal_max"], sl_r["acceptable_min"], sl_r["acceptable_max"]))
    ts = get("temp_scores").get(crop)
    if ts is not None and temp_score is None:
        comps["temperature"] = float(ts[idx])
    elif temp_score is not None:
        comps["temperature"] = float(temp_score)
    else:
        comps["temperature"] = np.nan
    return comps


def compute_agro_score(comps):
    vals = [comps[k] for k in ["ph", "rainfall", "texture", "slope", "temperature"]
            if not np.isnan(comps[k])]
    return float(np.mean(vals)) if vals else np.nan


def compute_crop_score(crop, idx):
    comps = compute_crop_components(crop, idx)
    return compute_agro_score(comps), comps


def get_raw_vals(idx):
    return {
        "soil_ph": float(get("ph_raw")[idx]),
        "soil_sand": float(get("sand_raw")[idx]),
        "soil_clay": float(get("clay_raw")[idx]),
        "slope_mean": float(get("slope_raw")[idx]),
        "rainfall_annual_mean": float(get("rain_annual")[idx]),
    }
