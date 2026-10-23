"""Phase 11C — Alternatives handler (excludes top crop)."""


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def handle(ctx: dict, meta: dict) -> dict:
    lt = ctx.get("long_term")
    if not lt:
        return {"answer": "Recommendation data is not available for this cell.", "facts": {}, "basis": []}

    best = lt.get("best_crop", "")
    second = lt.get("second_crop", "")
    all_scores = lt.get("all_scores", {})

    lines = [f"The top recommended crop is {best.title()}."]
    lines.append("Alternatives in order of suitability:")
    ranked = sorted(all_scores.items(), key=lambda x: x[1], reverse=True)
    alternatives = [(c, s) for c, s in ranked if c != best]

    for i, (crop, score) in enumerate(alternatives[:5]):
        lines.append(f"  {i+1}. {crop.title()}: {_pct(score)}/100")

    if not alternatives:
        lines.append("  (No other crops evaluated for this cell.)")

    if second:
        margin = lt.get("ranking_margin", 0)
        if margin < 0.05:
            lines.append(
                f"The margin between top crops is small ({margin:.3f}), suggesting multiple viable options."
            )

    answer = "\n".join(lines[:1]) + "\n" + "\n".join(lines[1:])
    facts = {"all_scores": {k: _pct(v) for k, v in all_scores.items()},
             "best_crop": best, "second_crop": second}
    follow_ups = [
        f"Compare {best} and {second}" if second else "What is recommended?",
        f"Why is {best} recommended?",
        "What can I plant now?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 4C"],
            "suggested_questions": follow_ups}
