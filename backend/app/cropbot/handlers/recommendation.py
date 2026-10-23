"""Phase 11 — Recommendation handler (recommend_here)."""
from backend.app.core.config import CROPS


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def handle(ctx: dict, meta: dict) -> dict:
    lt = ctx.get("long_term")
    sn = ctx.get("seasonal")
    pn = ctx.get("plant_now")
    if not lt:
        return {"answer": "Recommendation data is not available for this cell.", "facts": {}, "basis": []}

    best = lt["best_crop"]
    score = lt["best_score"]
    second = lt.get("second_crop", "")
    second_score = lt.get("second_score", 0)
    third = lt.get("third_crop", "")
    third_score = lt.get("third_score", 0)
    margin = lt.get("ranking_margin", 0)
    confidence = lt.get("ranking_confidence", "unknown")

    lines = [
        f"{best.title()} has the highest long-term agronomic suitability at this location "
        f"with a score of {_pct(score)}/100.",
    ]

    if second:
        diff = score - second_score
        if diff < 0.05:
            lines.append(
                f"{second.title()} is close at {_pct(second_score)}/100, "
                f"so the ranking is not decisive (margin: {margin:.3f})."
            )
        else:
            lines.append(f"{second.title()} is second at {_pct(second_score)}/100.")
    if third:
        lines.append(f"{third.title()} ranks third at {_pct(third_score)}/100.")

    if sn:
        best_s = sn.get("best_seasonal_crop", "")
        best_ss = sn.get("best_seasonal_score")
        if best_s and best_ss is not None:
            if best_s != best:
                lines.append(
                    f"For the current season, {best_s.title()} is the best seasonal option "
                    f"(score: {_pct(best_ss)}/100), differing from the long-term recommendation."
                )
            else:
                lines.append(
                    f"The long-term top crop ({best.title()}) also leads the seasonal assessment."
                )

    if pn:
        annual = pn.get("annual_crop_available_now")
        if annual:
            lines.append(f"{annual.title()} can be planted now as an annual option.")
        else:
            nw = pn.get("next_windows", {})
            if best in nw:
                lines.append(f"The next validated {best} window is {nw[best]}.")
            else:
                pw = pn.get("planting_status", "")
                if pw:
                    lines.append(f"Current planting status: {pw}.")

    answer = " ".join(lines)
    facts = {
        "best_crop": best,
        "best_score": _pct(score),
        "second_crop": second,
        "second_score": _pct(second_score),
        "third_crop": third,
        "third_score": _pct(third_score),
        "margin": margin,
        "confidence": confidence,
    }
    follow_ups = [
        f"Why is {best} recommended?",
        f"Compare {best} and {second}" if second else "What are the alternatives?",
        f"When can I plant {best}?",
        f"What limits {best} here?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 4C", "Phase 5B"],
            "suggested_questions": follow_ups[:4]}
