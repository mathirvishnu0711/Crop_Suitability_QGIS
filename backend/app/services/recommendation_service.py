"""Phase 8 — Recommendation service. Reuses Phase 4C-7 logic."""
import pandas as pd
import numpy as np
from backend.app.core.data_loader import get, get_cell_index
from backend.app.core.scoring import compute_crop_score, compute_crop_components, compute_agro_score

CROPS = ["maize", "groundnut", "cotton", "sorghum", "rice", "coconut"]
COMPONENT_KEYS = ["ph", "rainfall", "texture", "slope", "temperature"]
COMPONENT_NAMES = {"ph": "Soil pH", "rainfall": "Rainfall", "texture": "Soil Texture",
                   "slope": "Slope", "temperature": "Temperature"}


def _safe_float(v):
    if v is None:
        return None
    try:
        f = float(v)
        return None if np.isnan(f) or np.isinf(f) else f
    except (TypeError, ValueError):
        return None


def get_long_term(cell_id):
    idx = get_cell_index(cell_id)
    if idx is None:
        return None
    expl_df = get("expl_df")
    row = expl_df[expl_df["cell_id"] == cell_id]
    if len(row) == 0:
        return None
    r = row.iloc[0]
    return {
        "best_crop": str(r["best_crop"]),
        "best_score": float(r["best_score"]),
        "second_crop": str(r["second_crop"]),
        "second_score": float(r["second_score"]),
        "third_crop": str(r["third_crop"]),
        "third_score": float(r["third_score"]),
        "ranking_margin": float(r["ranking_margin"]),
        "ranking_confidence": str(r["ranking_confidence"]),
        "all_scores": {c: float(r[f"{c}_score"]) for c in CROPS},
    }


def get_seasonal(cell_id):
    seasonal_df = get("seasonal_df")
    cell_s = seasonal_df[seasonal_df["cell_id"] == cell_id]
    if len(cell_s) == 0:
        return None
    crops = {}
    for _, row in cell_s.iterrows():
        crops[str(row["crop"])] = {
            "seasonal_score": float(row["seasonal_score"]) if pd.notna(row["seasonal_score"]) else None,
            "plant_now_eligible": bool(row["plant_now_eligible"]),
            "planting_status": str(row["planting_status"]),
            "next_window": str(row["next_window_label"]),
            "next_window_year": int(row["next_window_year"]) if pd.notna(row["next_window_year"]) else None,
            "next_season": str(row["next_season_name"]) if pd.notna(row["next_season_name"]) else None,
        }
    best_crop = max(crops.keys(), key=lambda c: crops[c]["seasonal_score"] or -1)
    return {
        "best_seasonal_crop": best_crop,
        "best_seasonal_score": crops[best_crop]["seasonal_score"],
        "crops": crops,
    }


def get_plant_now(cell_id):
    seasonal = get_seasonal(cell_id)
    if seasonal is None:
        return None
    crops = seasonal["crops"]
    annual_available = None
    for crop in ["maize", "groundnut", "cotton", "sorghum", "rice"]:
        if crops.get(crop, {}).get("plant_now_eligible"):
            annual_available = crop
            break
    perennial = crops.get("coconut", {})
    return {
        "annual_crop_available_now": annual_available,
        "perennial_option": "coconut" if perennial.get("plant_now_eligible") else None,
        "recommendation": (
            f"September 2026: coconut is in its establishment window."
            if perennial.get("plant_now_eligible") else
            "September 2026: no annual crop is currently in its validated planting window."
        ),
        "next_windows": {c: v["next_window"] for c, v in crops.items()},
    }


def get_explanation(cell_id):
    idx = get_cell_index(cell_id)
    if idx is None:
        return None
    expl_df = get("expl_df")
    row = expl_df[expl_df["cell_id"] == cell_id]
    if len(row) == 0:
        return None
    r = row.iloc[0]
    best = str(r["best_crop"])
    comps = {}
    for ck in COMPONENT_KEYS:
        col = f"{best}_{ck}_score"
        comps[COMPONENT_NAMES[ck]] = float(r[col]) if col in r.index and pd.notna(r[col]) else None

    strong = []
    limiting = []
    for ck in COMPONENT_KEYS:
        col = f"{best}_{ck}_score"
        v = float(r[col]) if col in r.index and pd.notna(r[col]) else None
        name = COMPONENT_NAMES[ck]
        if v is not None and v >= 0.80:
            strong.append(name)
        elif v is not None and v < 0.50:
            limiting.append(name)

    return {
        "best_crop": best,
        "component_scores": comps,
        "strongest_factors": strong,
        "limiting_factors": limiting,
    }


def get_ml_evidence(cell_id):
    idx = get_cell_index(cell_id)
    if idx is None:
        return None
    ml = get("ml_evidence")
    val = float(ml[idx]) if pd.notna(ml[idx]) else None
    return {
        "available": val is not None,
        "evidence": val,
        "model_quality": "weak / experimental",
        "warning": ("SHAP explains the behavior of the experimental maize occurrence model. "
                    "It does not validate the model and does not explain the primary agronomic suitability score."),
    }


def compare_crops(cell_id, crop_a, crop_b):
    from backend.app.core.scoring import compute_crop_score
    idx = get_cell_index(cell_id)
    if idx is None:
        return None
    score_a, comps_a = compute_crop_score(crop_a, idx)
    score_b, comps_b = compute_crop_score(crop_b, idx)
    diff = score_a - score_b
    favor_a, favor_b, shared = [], [], []
    for ck in COMPONENT_KEYS:
        sa, sb = comps_a[ck], comps_b[ck]
        name = COMPONENT_NAMES[ck]
        if sa > sb + 0.05:
            favor_a.append(name)
        elif sb > sa + 0.05:
            favor_b.append(name)
        if sa < 0.50 and sb < 0.50:
            shared.append(name)
    return {
        "cell_id": cell_id, "crop_a": crop_a, "crop_b": crop_b,
        "score_a": round(_safe_float(score_a) or 0.0, 4), "score_b": round(_safe_float(score_b) or 0.0, 4),
        "difference": round(_safe_float(diff) or 0.0, 4),
        "favors": crop_a if diff > 0 else (crop_b if diff < 0 else "equal"),
        "component_comparison": {COMPONENT_NAMES[ck]: {"crop_a": round(_safe_float(comps_a[ck]) or 0.0, 4), "crop_b": round(_safe_float(comps_b[ck]) or 0.0, 4)} for ck in COMPONENT_KEYS},
        "factors_favoring_a": favor_a, "factors_favoring_b": favor_b,
        "shared_limitations": shared,
    }


def get_improvements(cell_id, crop):
    idx = get_cell_index(cell_id)
    if idx is None:
        return None
    comps, agro = {}, 0
    from backend.app.core.scoring import compute_crop_components, compute_agro_score
    comps = compute_crop_components(crop, idx)
    agro = compute_agro_score(comps)

    FC = {
        "Soil pH": {"category": "manageable", "action": "Soil testing and amendment (lime/sulfur).", "source": "TNAU Agritech Portal / ICAR"},
        "Rainfall": {"category": "conditionally_manageable", "action": "Irrigation where available.", "source": "TNAU / ICAR Water Management"},
        "Soil Texture": {"category": "structural", "action": "Manage organic matter; cannot change texture class.", "source": "TNAU Agritech Portal"},
        "Slope": {"category": "structural", "action": "Adapt practices (terracing, contour farming).", "source": "ICAR Soil & Water Conservation"},
        "Temperature": {"category": "structural", "action": "Select adapted varieties; adjust planting dates.", "source": "TNAU Agrometeorology"},
    }

    potentials = []
    for ck in COMPONENT_KEYS:
        name = COMPONENT_NAMES[ck]
        sc = comps[ck]
        if sc < 1.0:
            hyp = dict(comps)
            hyp[ck] = 1.0
            gain = compute_agro_score(hyp) - agro
        else:
            gain = 0.0
        fc = FC[name]
        potentials.append({
            "component": name, "component_key": ck,
            "current_score": round(_safe_float(sc) or 0.0, 4),
            "theoretical_gain": round(_safe_float(gain) or 0.0, 4),
            "category": fc["category"],
            "practical_action": fc["action"],
            "source": fc["source"],
        })
    potentials.sort(key=lambda x: x["theoretical_gain"], reverse=True)
    total_manageable = sum(p["theoretical_gain"] for p in potentials if p["category"] in ("manageable", "conditionally_manageable"))

    return {
        "cell_id": cell_id, "crop": crop,
        "current_agro_score": round(_safe_float(agro) or 0.0, 4),
        "improvement_potential": potentials,
        "total_manageable_gain": round(_safe_float(total_manageable) or 0.0, 4),
        "assessment": f"Theoretical improvement potential: +{total_manageable:.4f} through manageable factors." if total_manageable > 0.01 else "Limited improvement potential through manageable factors.",
        "warning": "Theoretical rule-based improvement potential only. Does not predict real-world outcomes.",
    }
