"""Phase 11 — Explanation handler (why_crop, limiting_factors)."""
from backend.app.services.recommendation_service import get_explanation


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def handle_why_crop(ctx: dict, meta: dict) -> dict:
    crop = meta.get("crop")
    if not crop:
        return {"answer": "Which crop would you like explained? Try 'Why is maize recommended?'", "facts": {}, "basis": []}

    explanation = ctx.get("explanation")
    if not explanation:
        return {"answer": "Explanation data is not available for this cell.", "facts": {}, "basis": []}

    best = explanation.get("best_crop", "")
    comps = explanation.get("component_scores", {})
    strongest = explanation.get("strongest_factors", [])
    limiting = explanation.get("limiting_factors", [])

    lt = ctx.get("long_term")
    is_best = (crop == best) if best else False
    all_scores = lt.get("all_scores", {}) if lt else {}
    crop_score = all_scores.get(crop)

    lines = []
    if is_best:
        lines.append(f"{crop.title()} is the top recommended crop for this location.")
    elif crop_score is not None:
        lines.append(f"{crop.title()} scores {_pct(crop_score)}/100 at this location.")
    else:
        lines.append(f"{crop.title()} is one of the evaluated crops.")

    if strongest:
        items = ", ".join(strongest[:3])
        lines.append(f"The strongest suitability factors are: {items}.")

    if limiting:
        items = ", ".join(limiting[:3])
        lines.append(f"The main limitations are: {items}.")

    comps_display = {}
    for k, v in comps.items():
        if v is not None:
            comps_display[k] = round(v, 2)
    if comps_display:
        top = sorted(comps_display.items(), key=lambda x: x[1], reverse=True)
        high = [f"{k} ({v:.2f})" for k, v in top if v >= 0.7][:3]
        low = [f"{k} ({v:.2f})" for k, v in top if v < 0.5][:3]
        if high:
            lines.append(f"High-scoring components: {', '.join(high)}.")
        if low:
            lines.append(f"Weak components: {', '.join(low)}.")

    if lt and lt.get("second_crop"):
        margin = lt.get("ranking_margin", 0)
        if margin < 0.05:
            lines.append(
                f"{crop.title()} and {lt['second_crop'].title()} are closely ranked "
                f"(margin: {margin:.3f})."
            )

    answer = " ".join(lines)
    facts = {"crop": crop, "component_scores": comps_display,
             "strongest_factors": strongest, "limiting_factors": limiting}
    follow_ups = [
        f"What limits {crop} here?",
        f"How can I improve {crop} suitability?",
        f"When can I plant {crop}?",
    ]
    if lt and lt.get("second_crop"):
        follow_ups.insert(1, f"Compare {crop} and {lt['second_crop']}")
    return {"answer": answer, "facts": facts, "basis": ["Phase 6"],
            "suggested_questions": follow_ups[:4]}


def handle_limiting(ctx: dict, meta: dict) -> dict:
    crop = meta.get("crop") or (ctx.get("long_term") or {}).get("best_crop")
    if not crop:
        return {"answer": "No crop context available.", "facts": {}, "basis": []}

    explanation = ctx.get("explanation")
    if not explanation:
        return {"answer": "Explanation data is not available.", "facts": {}, "basis": []}

    limiting = explanation.get("limiting_factors", [])
    comps = explanation.get("component_scores", {})

    lines = []
    if limiting:
        lines.append(f"The main factors limiting {crop.title()} suitability are:")
        for lf in limiting[:4]:
            if lf in comps and comps[lf] is not None:
                lines.append(f"  - {lf}: score {comps[lf]:.2f}")
            else:
                lines.append(f"  - {lf}")
    else:
        lines.append(f"No major limiting factors identified for {crop.title()}.")

    lines.append(
        "These are rule-based suitability components. "
        "Some factors (climate, terrain) are structural and cannot be managed."
    )

    answer = "\n".join(lines)
    facts = {"crop": crop, "limiting_factors": limiting,
             "component_scores": {k: round(v, 2) for k, v in comps.items() if v is not None}}
    follow_ups = [
        f"How can I improve {crop} suitability?",
        f"Why is {crop} recommended?",
        "What are the alternatives?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 6"],
            "suggested_questions": follow_ups}
