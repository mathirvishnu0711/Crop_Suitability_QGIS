"""Phase 11 — Experimental maize ML handler."""


def handle(ctx: dict, meta: dict) -> dict:
    ml = ctx.get("maize_ml")
    if not ml:
        return {"answer": "Maize ML evidence data is not available for this cell.", "facts": {}, "basis": []}

    available = ml.get("available", False)
    evidence = ml.get("evidence")
    quality = ml.get("model_quality", "unknown")
    warning = ml.get("warning", "")

    lines = []
    lines.append("The experimental maize ML model provides a secondary evidence signal.")

    if not available:
        lines.append("ML evidence is not available for this cell.")
    elif evidence is not None:
        lines.append(f"Maize ML evidence value: {evidence:.2f}.")
        if evidence > 0.6:
            lines.append("The model suggests favorable conditions for maize at this location.")
        elif evidence > 0.3:
            lines.append("The model suggests moderate conditions for maize.")
        else:
            lines.append("The model suggests unfavorable conditions for maize.")

    lines.append(f"Model quality: {quality}.")
    if warning:
        lines.append(warning)
    lines.append(
        "ML evidence is secondary and does not influence the primary agronomic suitability. "
        "SHAP values only explain the experimental model, not field outcomes."
    )

    answer = " ".join(lines)
    facts = {"available": available, "evidence": evidence, "model_quality": quality}
    follow_ups = [
        "What is recommended here?",
        "Why is the recommended crop suitable?",
        "What limits maize here?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 4B"],
            "suggested_questions": follow_ups}
