"""Phase 11 — Help handler."""


def handle(ctx: dict | None, meta: dict) -> dict:
    answer = (
        "I can help you understand crop suitability for the selected location.\n\n"
        "Try asking:\n"
        "- What do you suggest here?\n"
        "- Why is maize recommended?\n"
        "- Compare maize and rice\n"
        "- What are the alternatives?\n"
        "- Can I plant maize now?\n"
        "- When can I plant sorghum?\n"
        "- What limits maize here?\n"
        "- How can I improve maize suitability?\n"
        "- What if I grow groundnut instead?\n"
        "- What if pH becomes 6.5?\n"
        "- Why is seasonal best different?\n"
        "- What does the maize ML model say?\n\n"
        "Select a location on the map or in QGIS first, then ask questions about it."
    )
    return {
        "answer": answer,
        "facts": {},
        "basis": [],
        "suggested_questions": [
            "What do you suggest here?",
            "What are the alternatives?",
            "What can I plant now?",
        ],
    }
