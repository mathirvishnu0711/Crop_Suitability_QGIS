"""Phase 11C — Seasonal and planting handlers (cleaned up)."""
from backend.app.core.config import REFERENCE_MONTH, REFERENCE_YEAR

MONTH_NAMES = {
    1: "January", 2: "February", 3: "March", 4: "April",
    5: "May", 6: "June", 7: "July", 8: "August",
    9: "September", 10: "October", 11: "November", 12: "December",
}


def _pct(v):
    if v is None:
        return 0
    return round(v * 100)


def _infer_current_window(next_window: str) -> str:
    """Infer the current window string from the next window and reference date."""
    if not next_window:
        return ""
    month_name = MONTH_NAMES.get(REFERENCE_MONTH, "")
    if "Jun-Sep" in next_window:
        return "Jun-Sep"
    if "Oct-Nov" in next_window:
        return "Oct-Nov"
    if "Jul" in next_window:
        return "Jul"
    parts = next_window.split()
    if len(parts) >= 1:
        return parts[0]
    return next_window


def handle_seasonal(ctx: dict, meta: dict) -> dict:
    sn = ctx.get("seasonal")
    lt = ctx.get("long_term")
    if not sn:
        return {"answer": "Seasonal data is not available for this cell.", "facts": {}, "basis": []}

    best_s = sn.get("best_seasonal_crop", "")
    best_ss = sn.get("best_seasonal_score")
    crops = sn.get("crops", {})

    lines = []
    month_name = MONTH_NAMES.get(REFERENCE_MONTH, f"month {REFERENCE_MONTH}")
    lines.append(f"For the {month_name} {REFERENCE_YEAR} assessment period:")

    if best_s and best_ss is not None:
        lines.append(f"{best_s.title()} is the top seasonal crop (score: {_pct(best_ss)}/100).")

    if lt:
        best_lt = lt.get("best_crop", "")
        if best_s and best_lt and best_s != best_lt:
            lt_score = lt.get("best_score", 0)
            lines.append(
                f"This differs from the long-term recommendation ({best_lt.title()}, "
                f"score: {_pct(lt_score)}/100). Seasonal conditions currently favor {best_s.title()}."
            )
        elif best_s and best_lt and best_s == best_lt:
            lines.append(
                "At this location they are not different. "
                f"{best_s.title()} is both the long-term and seasonal leader. "
                "Seasonal ranking additionally considers validated current-season rainfall, "
                "temperature and planting-calendar evidence, so rankings can differ at other cells."
            )

    eligible = [c.title() for c, info in crops.items() if info.get("plant_now_eligible")]
    if eligible:
        lines.append(f"Crops eligible for planting now: {', '.join(eligible)}.")
    else:
        lines.append("No validated annual sowing window is currently active.")

    answer = " ".join(lines)
    facts = {"best_seasonal_crop": best_s, "best_seasonal_score": _pct(best_ss), "crops": crops}
    follow_ups = [
        "What can I plant now?",
        f"When can I plant {best_s}?" if best_s else "When is the next planting window?",
    ]
    if best_s and best_lt and best_s != best_lt:
        follow_ups.append("Why is the seasonal best different from long-term?")
    return {"answer": answer, "facts": facts, "basis": ["Phase 5B"],
            "suggested_questions": follow_ups}


def handle_plant_now(ctx: dict, meta: dict) -> dict:
    pn = ctx.get("plant_now")
    if not pn:
        return {"answer": "Plant-now data is not available for this cell.", "facts": {}, "basis": []}

    annual = pn.get("annual_crop_available_now")
    perennial = pn.get("perennial_option")
    rec = pn.get("recommendation", "")
    nw = pn.get("next_windows", {})

    lines = []
    month_name = MONTH_NAMES.get(REFERENCE_MONTH, f"month {REFERENCE_MONTH}")
    lines.append(f"As of {month_name} {REFERENCE_YEAR}:")

    if annual:
        lines.append(f"{annual.title()} can be planted now.")
    else:
        lines.append("No validated annual sowing window is currently active.")

    if perennial:
        lines.append(f"{perennial.title()} is available as a perennial option.")

    if rec:
        lines.append(rec)

    if nw:
        items = [f"{c.title()}: {w}" for c, w in list(nw.items())[:3]]
        lines.append("Upcoming windows: " + "; ".join(items) + ".")

    answer = " ".join(lines)
    facts = {"annual_crop_available_now": annual, "perennial_option": perennial,
             "recommendation": rec, "next_windows": nw}
    follow_ups = [
        f"When can I plant {annual}?" if annual else "When is the next planting window?",
        "What is suitable this season?",
        "What else can I grow?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 5B"],
            "suggested_questions": follow_ups}


def handle_planting_window(ctx: dict, meta: dict) -> dict:
    crop = meta.get("crop")
    if not crop:
        crop = (ctx.get("long_term") or {}).get("best_crop")
    if not crop:
        return {"answer": "Which crop's planting window are you asking about?", "facts": {}, "basis": []}

    sn = ctx.get("seasonal")
    pn = ctx.get("plant_now")

    lines = []
    nw = {}
    if pn and pn.get("next_windows"):
        nw = pn["next_windows"]
    if sn and sn.get("crops", {}).get(crop):
        ci = sn["crops"][crop]
        if ci.get("next_window"):
            nw[crop] = ci["next_window"]

    pw_status = ""
    if sn and sn.get("crops", {}).get(crop):
        pw_status = sn["crops"][crop].get("planting_status", "")
        plant_now_eligible = sn["crops"][crop].get("plant_now_eligible", False)
    else:
        plant_now_eligible = False

    if pw_status == "IN_WINDOW" or plant_now_eligible:
        current_w = _infer_current_window(nw.get(crop, ""))
        year_str = str(REFERENCE_YEAR)
        if current_w:
            lines.append(
                f"{crop.title()} is currently within its validated {current_w} {year_str} "
                f"establishment window, so it is eligible for planting now."
            )
        else:
            lines.append(
                f"{crop.title()} is currently within its validated planting window "
                f"and is eligible for planting now."
            )
        if crop in nw:
            lines.append(
                f"If this window is missed, the next validated window is {nw[crop]}."
            )
    elif crop in nw:
        lines.append(f"The next validated {crop.title()} planting window is {nw[crop]}.")
    elif nw:
        all_windows = "; ".join(f"{c.title()}: {w}" for c, w in list(nw.items())[:3])
        lines.append(f"Upcoming planting windows: {all_windows}.")
    else:
        lines.append(f"No upcoming {crop.title()} planting window is available in the current data.")

    if pw_status and pw_status != "IN_WINDOW":
        lines.append(f"Current status: {pw_status}.")

    lines.append("All planting windows are validated from the project knowledge base.")

    answer = " ".join(lines)
    facts = {"crop": crop, "next_windows": nw, "planting_status": pw_status,
             "plant_now_eligible": plant_now_eligible}
    follow_ups = [
        f"Can I plant {crop} now?",
        "What is suitable this season?",
        "What are the alternatives?",
    ]
    return {"answer": answer, "facts": facts, "basis": ["Phase 5B"],
            "suggested_questions": follow_ups}
