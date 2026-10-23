"""Phase 11B — Unsupported scope handler."""


UNSUPPORTED_RESPONSES = {
    "yield": (
        "Yield prediction is outside the current validated system. "
        "This project provides crop suitability, seasonal suitability, "
        "planting windows, explanations, comparisons and what-if analysis, "
        "but it does not contain a validated yield prediction model."
    ),
    "fertilizer": (
        "The current system does not contain a validated fertilizer-dose "
        "recommendation for this location. A local soil test and "
        "crop-specific extension recommendation would be needed."
    ),
    "pesticide": (
        "The current system does not contain a validated pesticide "
        "recommendation. Please consult local agricultural extension "
        "services for crop-specific pest management guidance."
    ),
    "market_price": (
        "Market price analysis is outside the current validated system. "
        "This project focuses on agronomic suitability, not economic forecasting."
    ),
    "profit": (
        "Profit and revenue estimation is outside the current system scope. "
        "This project evaluates agronomic suitability, not financial outcomes."
    ),
    "irrigation": (
        "The current system does not contain a validated irrigation-quantity "
        "model for this location. Local hydrological conditions and "
        "crop-specific water requirements would need separate assessment."
    ),
}


def handle(ctx: dict | None, meta: dict) -> dict:
    unsupported_type = meta.get("unsupported_type", "unsupported")
    answer = UNSUPPORTED_RESPONSES.get(unsupported_type,
        "This question is outside the current validated system scope. "
        "The system covers crop suitability, seasonal analysis, planting windows, "
        "explanations, comparisons, and what-if scenarios.")

    return {
        "answer": answer,
        "facts": {"unsupported_type": unsupported_type},
        "basis": [],
        "suggested_questions": [
            "What do you suggest here?",
            "What are the alternatives?",
            "When can I plant the best crop?",
        ],
    }
