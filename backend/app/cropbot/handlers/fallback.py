"""Phase 11B — Concise fallback for ambiguous questions."""


def handle(ctx: dict | None, meta: dict) -> dict:
    answer = (
        "I couldn't determine exactly what you want to know about this location. "
        "You can ask about recommendation, alternatives, planting time, "
        "limiting factors, crop comparison or improvement."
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
