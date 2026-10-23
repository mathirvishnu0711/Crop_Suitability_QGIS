"""Phase 11 — Improvement handler."""
from backend.app.services.recommendation_service import get_improvements


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def handle(ctx: dict, meta: dict) -> dict:
    cell_id = ctx["cell_id"]
    crop = meta.get("crop") or (ctx.get("long_term") or {}).get("best_crop")
    if not crop:
        return {"answer": "Which crop would you like improvement suggestions for?", "facts": {}, "basis": []}

    result = get_improvements(cell_id, crop)
    if not result:
        return {"answer": f"Improvement data is not available for {crop}.", "facts": {}, "basis": []}

    current_score = result.get("current_agro_score", 0)
    potential = result.get("improvement_potential", [])
    total_gain = result.get("total_manageable_gain", 0)
    assessment = result.get("assessment", "")
    warning = result.get("warning", "")

    lines = [f"{crop.title()} current agronomic score: {_pct(current_score)}/100."]

    if potential:
        manageable = [p for p in potential if p.get("category") in ("manageable", "potentially_manageable")]
        structural = [p for p in potential if p.get("category") in ("structural", "contextual")]

        if manageable:
            lines.append("Potentially manageable improvements:")
            for p in manageable[:3]:
                comp = p.get("component", "")
                gain = p.get("theoretical_gain", 0)
                action = p.get("practical_action", "")
                lines.append(f"  - {comp}: potential gain +{gain:.2f} - {action}")

        if structural:
            items = [p.get("component", "") for p in structural[:3]]
            lines.append(f"Structural/contextual factors (not directly manageable): {', '.join(items)}.")

    if total_gain > 0:
        lines.append(f"Total theoretical manageable gain: +{total_gain:.2f}.")
    else:
        lines.append("No significant manageable improvement potential identified.")

    if assessment:
        lines.append(assessment)
    if warning:
        lines.append(warning)

    answer = " ".join(lines)
    facts = {"crop": crop, "current_score": _pct(current_score),
             "total_manageable_gain": round(total_gain, 2), "improvement_potential": potential}
    follow_ups = [
        "What if I change the soil pH?",
        f"Why is {crop} recommended?",
        "What are the alternatives?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 7"],
            "suggested_questions": follow_ups}
