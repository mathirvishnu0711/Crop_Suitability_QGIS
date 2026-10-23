"""Phase 11B — Deterministic intent router with follow-up resolution."""
import re
from backend.app.core.config import CROPS

CROP_ALIASES = {
    "maize": "maize", "corn": "maize", "makka": "maize",
    "groundnut": "groundnut", "peanut": "groundnut",
    "cotton": "cotton", "patti": "cotton",
    "sorghum": "sorghum", "cholam": "sorghum", "jowar": "sorghum",
    "rice": "rice", "paddy": "rice", "arisi": "rice",
    "coconut": "coconut", "thengai": "coconut",
}

ALL_CROPS = list(set(CROP_ALIASES.values()))

UNSUPPORTED_PATTERNS = [
    r"\byield\b", r"\bproduction (quantity|per)\b", r"\btonn?es? per\b",
    r"\bkg per (hectare|acre|h[aA])\b", r"\bquintal\b",
    r"\bfertilizer (dosage|dose|amount|quantity)\b", r"\burea\b",
    r"\bhow much (fertilizer|urea|dap|mop|npk)\b",
    r"\birrigation (quantity|amount|volume)\b",
    r"\bmarket (price|rate|cost)\b", r"\bprofit\b", r"\brevenue\b",
    r"\bpesticide (dosage|dose|amount)\b", r"\binsecticide\b",
    r"\bwhat will be the yield\b", r"\bpredict.*yield\b",
]

PRONOUNS = {"it", "this crop", "that crop", "the best crop",
            "the recommended crop", "this one", "that one"}

FOLLOWUP_BARE = {
    ("recommend_here",): None,
}


def extract_crop(text: str) -> str | None:
    lower = text.lower()
    for alias, crop in CROP_ALIASES.items():
        if re.search(r'\b' + re.escape(alias) + r'\b', lower):
            return crop
    return None


def _is_pronoun(text: str) -> bool:
    lower = text.lower().strip().rstrip("?!.")
    return lower in PRONOUNS


def extract_float_value(text: str, keyword: str) -> float | None:
    pattern = rf'\b{keyword}\b.*?(\d+(?:\.\d+)?)'
    m = re.search(pattern, text.lower())
    if m:
        return float(m.group(1))
    pattern2 = rf'(\d+(?:\.\d+)?)\b.*?{keyword}\b'
    m2 = re.search(pattern2, text.lower())
    if m2:
        return float(m2.group(1))
    return None


def _detect_unsupported(text: str) -> str | None:
    lower = text.lower()
    for pat in UNSUPPORTED_PATTERNS:
        if re.search(pat, lower):
            if re.search(r'\byield\b', lower):
                return "yield"
            if re.search(r'\b(fertilizer|urea|dap|mop|npk|fertilizer (dosage|dose))\b', lower):
                return "fertilizer"
            if re.search(r'\b(pesticide|insecticide)\b', lower):
                return "pesticide"
            if re.search(r'\bmarket (price|rate|cost)\b', lower):
                return "market_price"
            if re.search(r'\b(profit|revenue)\b', lower):
                return "profit"
            if re.search(r'\birrigation (quantity|amount)\b', lower):
                return "irrigation"
            return "unsupported"
    return None


def _resolve_crop_from_state(crop: str | None, state: dict,
                              current_recrop: str | None) -> str | None:
    if crop:
        return crop
    if state.get("last_crop"):
        return state["last_crop"]
    if current_recrop:
        return current_recrop
    return None


def route_message(message: str, state: dict | None = None,
                  current_recommended_crop: str | None = None) -> tuple[str, dict]:
    lower = message.lower().strip()
    meta: dict = {}
    last_intent = state.get("last_intent") if state else None
    last_crop = state.get("last_crop") if state else None

    # 1. Explicit unsupported scope (highest priority)
    unsupported_type = _detect_unsupported(lower)
    if unsupported_type:
        return "unsupported_scope", {"unsupported_type": unsupported_type}

    # 2. Explicit "help" intent
    if re.search(r'\b(help|what can (i ask|this bot|you)|what can you do|commands?)\b', lower):
        return "help", {}

    # 3. Bare follow-up words using conversation state
    bare_words = lower.rstrip("?!.")
    if bare_words in ("why", "how", "when", "where"):
        if state and last_intent:
            if bare_words == "why":
                crop = last_crop or current_recommended_crop
                if crop:
                    return "why_crop", {"crop": crop}
                return "why_crop", {}
            elif bare_words == "when":
                crop = last_crop or current_recommended_crop
                if crop:
                    return "planting_window", {"crop": crop}
                return "planting_window", {}
            elif bare_words == "how":
                crop = last_crop or current_recommended_crop
                if crop:
                    return "improvements", {"crop": crop}
                return "improvements", {}
        return "recommend_here", {}

    if bare_words in ("alternatives?", "what else?", "other options?"):
        return "alternatives", {}

    # 4. Pronoun follow-ups
    if _is_pronoun(lower) and state:
        if last_intent in ("recommend_here", "why_crop", None):
            crop = current_recommended_crop or last_crop
            if crop:
                return "why_crop", {"crop": crop}
        if last_intent in ("plant_now", "planting_window"):
            crop = last_crop or current_recommended_crop
            if crop:
                return "planting_window", {"crop": crop}
        if last_intent == "limiting_factors":
            crop = last_crop or current_recommended_crop
            if crop:
                return "limiting_factors", {"crop": crop}
        if last_intent == "improvements":
            crop = last_crop or current_recommended_crop
            if crop:
                return "improvements", {"crop": crop}
        if last_intent == "compare_crops":
            crop = last_crop or current_recommended_crop
            if crop:
                return "why_crop", {"crop": crop}
        crop = current_recommended_crop or last_crop
        if crop:
            return "why_crop", {"crop": crop}

    # 5. "what about [crop]" / "and [crop]" / "what about [crop]?"
    what_about = re.match(r'(?:what about|and|or)\s+(?:the\s+)?(\w+)', lower)
    if what_about:
        named_crop = extract_crop(what_about.group(1))
        if named_crop:
            if state and last_intent in ("recommend_here", "why_crop"):
                prev_crop = current_recommended_crop or last_crop
                if prev_crop and named_crop != prev_crop:
                    return "compare_crops", {"crop_a": prev_crop, "crop_b": named_crop}
                return "why_crop", {"crop": named_crop}
            return "why_crop", {"crop": named_crop}

    # 6. "when can I plant it" / "when can I plant [crop]" (check BEFORE plant_now)
    if re.search(r'\bwhen\b.*\b(plant|sow)\b', lower):
        crop = extract_crop(lower)
        if not crop and re.search(r'\bit\b', lower):
            crop = last_crop or current_recommended_crop
        if crop:
            meta["crop"] = crop
            return "planting_window", meta
        return "planting_window", {}

    # 7. "can I plant it now" / "can I plant [crop] now"
    if re.search(r'\bcan i plant\b', lower):
        crop = extract_crop(lower)
        if not crop and re.search(r'\bit\b', lower):
            crop = last_crop or current_recommended_crop
        if crop:
            meta["crop"] = crop
            return "plant_now", meta
        return "plant_now", {}

    # 8. "what limits it" / "what limits [crop]"
    if re.search(r'\bwhat\b.*\blimit', lower):
        crop = extract_crop(lower)
        if not crop and re.search(r'\bit\b', lower):
            crop = last_crop or current_recommended_crop
        if crop:
            meta["crop"] = crop
            return "limiting_factors", meta
        return "limiting_factors", {}

    # 9. "how can I improve it" / "how to improve [crop]"
    if re.search(r'\b(how|can)\b.*\bimprov', lower):
        crop = extract_crop(lower)
        if not crop and re.search(r'\bit\b', lower):
            crop = last_crop or current_recommended_crop
        if crop:
            meta["crop"] = crop
            return "improvements", meta
        return "improvements", {}

    # 10. "why not [crop]"
    if re.search(r'\bwhy not\b', lower):
        crop = extract_crop(lower)
        if crop:
            return "why_crop", {"crop": crop}

    # 11. General pattern matching — first match wins
    INTENT_PATTERNS = [
        ("seasonal_status", [
            r"\bwhy is seasonal\b",
            r"\bseasonal (best|status|score|difference|different)\b",
            r"\bwhy (is|are)\b.+\bseasonal\b",
            r"\bthis season\b",
            r"\bseasonal\b",
            r"\bseason (good|suitable|best)\b",
            r"\bcurrent season\b",
        ]),
        ("planting_window", [
            r"\bwhen (should|can|to)\b.*\b(plant|sow)\b",
            r"\bplanting (window|season|time|period)\b",
            r"\bnext (season|window|time)\b",
            r"\bwhen is\b.+\b(season|window)\b",
        ]),
        ("recommend_here", [
            r"\b(suggest|recommend|what crop|what should|best crop|suitable|what do you suggest)\b",
            r"\bwhat (crop|can|should)\b.*(grow|plant|do)",
            r"\b(grow|plant|cultivat)\b.*\bhere\b",
            r"\bwhat do u suggest\b",
            r"\bwhich crop\b",
        ]),
        ("why_crop", [
            r"\bwhy\b.*(maize|groundnut|cotton|sorghum|rice|coconut)",
            r"\bwhy\b.*(recommended|suitable|favored|best|top|chosen)",
            r"\bwhy (not|is)\b",
            r"\bwhy this (crop|one)\b",
        ]),
        ("compare_crops", [
            r"\bcompare\b",
            r"\binstead of\b",
            r"\bvs\.?\b",
            r"\b(better|worse) than\b",
        ]),
        ("alternatives", [
            r"\balternatives?\b",
            r"\bwhat else\b",
            r"\bother (crops?|options?)\b",
            r"\bsecond.?best\b",
            r"\bthird\b",
        ]),
        ("limiting_factors", [
            r"\blimit(ing|ation)s?\b",
            r"\bwhat is limiting\b",
            r"\bproblem\b",
            r"\bwhat is wrong\b",
            r"\bconstraints?\b",
        ]),
        ("improvements", [
            r"\bimprov(e|ement|ing)\b",
            r"\bwhat can be (improved|managed|done)\b",
            r"\bmanageable\b",
            r"\bbetter\b.*\bsuitability\b",
            r"\bhow to improve\b",
        ]),
        ("plant_now", [
            r"\bplant (now|today|this)\b",
            r"\bcan i (plant|sow)\b",
            r"\bsow (now|today|this)\b",
            r"\bplanting now\b",
            r"\bis it good to plant\b",
            r"\bwhat can i plant now\b",
        ]),
        ("what_if_crop", [
            r"\bwhat if\b.+\b(grow|choose|plant|select|use)\b",
            r"\bwhat if\b.+(maize|groundnut|cotton|sorghum|rice|coconut)\b",
            r"\bwhat about\b.+(maize|groundnut|cotton|sorghum|rice|coconut)\b",
        ]),
        ("what_if_environment", [
            r"\bwhat if\b.+(ph|rainfall|temperature|slope|elevation)\b",
            r"\bwhat (happens|would)\b.*\bif\b",
            r"\bif (ph|rainfall|temperature|slope) (becomes?|increases?|decreases?|improves?)\b",
        ]),
        ("maize_ml", [
            r"\bmaize\b.+\b(ml|model|machine learn|shap|experimental)\b",
            r"\b(ml|model|machine learn|shap|experimental)\b.+\bmaize\b",
            r"\bwhat does\b.+\bml\b",
            r"\bmaize ml\b",
            r"\bmaize model\b",
        ]),
    ]

    for intent, patterns in INTENT_PATTERNS:
        for pat in patterns:
            if re.search(pat, lower):
                if intent == "compare_crops":
                    crops_found = [c for c in CROPS if re.search(r'\b' + re.escape(c) + r'\b', lower)]
                    if len(crops_found) >= 2:
                        meta["crop_a"] = crops_found[0]
                        meta["crop_b"] = crops_found[1]
                    elif last_crop:
                        second = extract_crop(lower)
                        if second and second != last_crop:
                            meta["crop_a"] = last_crop
                            meta["crop_b"] = second
                        else:
                            meta["crop_a"] = last_crop
                            meta["crop_b"] = second
                    else:
                        meta["crop_a"] = extract_crop(lower)
                        meta["crop_b"] = None
                elif intent in ("why_crop", "what_if_crop"):
                    crop = extract_crop(lower)
                    if crop:
                        meta["crop"] = crop
                    elif last_crop:
                        meta["crop"] = last_crop
                    elif current_recommended_crop:
                        meta["crop"] = current_recommended_crop
                elif intent in ("plant_now", "planting_window", "limiting_factors",
                                "improvements", "seasonal_status"):
                    crop = extract_crop(lower)
                    if crop:
                        meta["crop"] = crop
                    elif last_crop:
                        meta["crop"] = last_crop
                    elif current_recommended_crop:
                        meta["crop"] = current_recommended_crop
                elif intent == "what_if_environment":
                    for kw in ("soil_ph", "rainfall", "temperature", "slope"):
                        val = extract_float_value(lower, kw)
                        if val is not None:
                            meta.setdefault("overrides", {})[kw] = val
                    display_map = {
                        "soil_ph": "ph", "rainfall": "rainfall",
                        "temperature": "temperature", "slope": "slope",
                    }
                    for key, display in display_map.items():
                        val = extract_float_value(lower, display)
                        if val is not None and key not in meta.get("overrides", {}):
                            meta.setdefault("overrides", {})[key] = val
                return intent, meta

    # 12. Bare crop name
    crop = extract_crop(lower)
    if crop:
        if state and last_intent in ("recommend_here", "why_crop"):
            return "why_crop", {"crop": crop}
        return "why_crop", {"crop": crop}

    # 13. Ambiguous fallback (not full help)
    return "fallback", {}
