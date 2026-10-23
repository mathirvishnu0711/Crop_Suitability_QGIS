"""Phase 11B — Dispatches intent to handler and builds final response."""
from backend.app.cropbot.handlers import (
    recommendation, explanation, comparison, seasonal, improvement,
    what_if, maize_ml, alternatives, help as help_mod,
    unsupported, fallback,
)


def build_response(intent: str, ctx: dict, meta: dict) -> dict:
    cell_id = ctx["cell_id"] if ctx else None

    if intent == "recommend_here":
        result = recommendation.handle(ctx, meta)
    elif intent == "why_crop":
        result = explanation.handle_why_crop(ctx, meta)
    elif intent == "compare_crops":
        result = comparison.handle(ctx, meta)
    elif intent == "alternatives":
        result = alternatives.handle(ctx, meta)
    elif intent == "limiting_factors":
        result = explanation.handle_limiting(ctx, meta)
    elif intent == "improvements":
        result = improvement.handle(ctx, meta)
    elif intent == "plant_now":
        result = seasonal.handle_plant_now(ctx, meta)
    elif intent == "planting_window":
        result = seasonal.handle_planting_window(ctx, meta)
    elif intent == "seasonal_status":
        result = seasonal.handle_seasonal(ctx, meta)
    elif intent == "what_if_crop":
        result = what_if.handle_crop(ctx, meta)
    elif intent == "what_if_environment":
        result = what_if.handle_environment(ctx, meta)
    elif intent == "maize_ml":
        result = maize_ml.handle(ctx, meta)
    elif intent == "unsupported_scope":
        result = unsupported.handle(ctx, meta)
    elif intent == "fallback":
        result = fallback.handle(ctx, meta)
    elif intent == "help":
        result = help_mod.handle(ctx, meta)
    else:
        result = fallback.handle(ctx, meta)

    result["intent"] = intent
    result["context_cell_id"] = cell_id
    return result
