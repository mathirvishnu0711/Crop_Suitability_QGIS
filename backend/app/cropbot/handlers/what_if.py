"""Phase 11 — What-if handlers (crop scenario and environment scenario)."""
from backend.app.services.what_if_service import evaluate_what_if
from backend.app.core.config import CROPS


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def handle_crop(ctx: dict, meta: dict) -> dict:
    cell_id = ctx["cell_id"]
    crop = meta.get("crop")
    if not crop:
        return {"answer": "Which crop scenario would you like? Try 'What if I grow groundnut instead?'", "facts": {}, "basis": []}

    lt = ctx.get("long_term")
    current_best = (lt or {}).get("best_crop", "")
    if crop == current_best:
        return {"answer": f"{crop.title()} is already the top recommended crop here.", "facts": {}, "basis": ["Phase 4C"]}

    result = evaluate_what_if(cell_id, crop, {})
    if not result:
        return {"answer": f"What-if data is not available for {crop}.", "facts": {}, "basis": []}

    orig_score = result.get("original", {}).get("agronomic_score", 0)
    scen_score = result.get("scenario", {}).get("agronomic_score", 0)
    diff = result.get("difference", 0)
    interp = result.get("interpretation", "")
    warning = result.get("warning", "")

    lines = [
        f"If you grow {crop.title()} here: agronomic score {_pct(scen_score)}/100 "
        f"(current best: {_pct(orig_score)}/100, difference: {diff * 100:+.1f})."
    ]
    if interp:
        lines.append(interp)
    if warning:
        lines.append(warning)
    else:
        lines.append("Hypothetical rule-based scenario, not a predicted farm outcome.")

    answer = " ".join(lines)
    facts = {"crop": crop, "original_score": _pct(orig_score),
             "scenario_score": _pct(scen_score), "difference": round(diff * 100, 1)}
    follow_ups = [
        f"Why is {current_best} recommended?" if current_best else "What is recommended?",
        "What can I improve?",
        "What if I change the soil pH?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 7"],
            "suggested_questions": follow_ups}


def handle_environment(ctx: dict, meta: dict) -> dict:
    cell_id = ctx["cell_id"]
    overrides = meta.get("overrides", {})
    if not overrides:
        return {
            "answer": "What environmental change would you like to simulate? "
                      "Try 'What if pH becomes 6.5?' or 'What if rainfall becomes 900?'",
            "facts": {}, "basis": [],
        }

    crop = meta.get("crop") or (ctx.get("long_term") or {}).get("best_crop", "maize")
    result = evaluate_what_if(cell_id, crop, overrides)
    if not result:
        return {"answer": "What-if scenario could not be evaluated.", "facts": {}, "basis": []}

    orig_score = result.get("original", {}).get("agronomic_score", 0)
    scen_score = result.get("scenario", {}).get("agronomic_score", 0)
    diff = result.get("difference", 0)
    interp = result.get("interpretation", "")
    warning = result.get("warning", "")
    changed = result.get("changed_components", [])

    override_str = ", ".join(f"{k}={v}" for k, v in overrides.items())
    lines = [
        f"Scenario for {crop.title()} with {override_str}: "
        f"agronomic score changes from {_pct(orig_score)}/100 to {_pct(scen_score)}/100 "
        f"(difference: {diff * 100:+.1f})."
    ]
    if changed:
        lines.append(f"Affected components: {', '.join(changed)}.")
    if interp:
        lines.append(interp)
    if warning:
        lines.append(warning)
    else:
        lines.append("Hypothetical rule-based scenario, not a predicted farm outcome.")

    answer = " ".join(lines)
    facts = {"crop": crop, "overrides": overrides, "original_score": _pct(orig_score),
             "scenario_score": _pct(scen_score), "difference": round(diff * 100, 1)}
    follow_ups = [
        "What can I improve?",
        f"Why is {crop.title()} recommended?",
        "Compare crops at this location.",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 7"],
            "suggested_questions": follow_ups}
