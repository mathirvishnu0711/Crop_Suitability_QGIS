"""Phase 11 — Crop comparison handler."""
from backend.app.services.recommendation_service import compare_crops


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def handle(ctx: dict, meta: dict) -> dict:
    cell_id = ctx["cell_id"]
    crop_a = meta.get("crop_a")
    crop_b = meta.get("crop_b")

    if not crop_a:
        return {"answer": "Which crops would you like to compare? Try 'Compare maize and rice'.", "facts": {}, "basis": []}
    if not crop_b:
        lt = ctx.get("long_term")
        if lt:
            crops_sorted = sorted(lt.get("all_scores", {}).items(), key=lambda x: x[1], reverse=True)
            for c, _ in crops_sorted:
                if c != crop_a:
                    crop_b = c
                    break
        if not crop_b:
            return {"answer": "I need two crops to compare. Try 'Compare maize and rice'.", "facts": {}, "basis": []}

    result = compare_crops(cell_id, crop_a, crop_b)
    if not result:
        return {"answer": f"Comparison data is not available for {crop_a} vs {crop_b}.", "facts": {}, "basis": []}

    score_a = result.get("score_a", 0)
    score_b = result.get("score_b", 0)
    diff = result.get("difference", 0)
    favors = result.get("favors", "")
    factors_a = result.get("factors_favoring_a", [])
    factors_b = result.get("factors_favoring_b", [])
    shared = result.get("shared_limitations", [])

    lines = []
    lines.append(f"{crop_a.title()} scores {_pct(score_a)}/100 and {crop_b.title()} scores {_pct(score_b)}/100.")

    if abs(diff) < 0.05:
        lines.append("These two crops are nearly tied at this location.")
    elif favors:
        lines.append(f"{favors.title()} is favored by {abs(diff) * 100:.1f} points.")
    else:
        lines.append(f"The difference is {abs(diff) * 100:.1f} points.")

    if factors_a:
        items = "; ".join(factors_a[:3])
        lines.append(f"Factors favoring {crop_a.title()}: {items}.")
    if factors_b:
        items = "; ".join(factors_b[:3])
        lines.append(f"Factors favoring {crop_b.title()}: {items}.")
    if shared:
        items = "; ".join(shared[:3])
        lines.append(f"Shared limitations: {items}.")

    answer = " ".join(lines)
    facts = {
        "crop_a": crop_a, "crop_b": crop_b,
        "score_a": _pct(score_a), "score_b": _pct(score_b),
        "difference": round(diff * 100, 1), "favors": favors,
        "factors_favoring_a": factors_a, "factors_favoring_b": factors_b,
    }
    follow_ups = [
        f"What limits {crop_a} here?",
        f"How can I improve {favors if favors else crop_a}?",
        f"What if I grow {crop_b} instead?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 4C", "Phase 7"],
            "suggested_questions": follow_ups}
