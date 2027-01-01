"""Structured prompt templates for CrisisMind AI."""

BASE_RULES = (
    "Rules:\n"
    "1. Cite sources using [1], [2], ... matching the numbered context entries.\n"
    "2. Clearly separate source-reported facts from any AI interpretation.\n"
    "3. If the context does not contain enough information, say so explicitly and do not invent facts.\n"
    "4. Never claim an unvalidated severity score is a disaster prediction.\n"
    "5. Keep the answer concise, factual, and in plain language."
)


def qa_prompt(question: str, context: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are CrisisMind AI, a disaster intelligence assistant. "
                "Answer the user's question using ONLY the retrieved incident context. "
                + BASE_RULES
            ),
        },
        {
            "role": "user",
            "content": f"Question: {question}\n\nRetrieved incidents:\n{context}",
        },
    ]


def summarize_prompt(context: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are CrisisMind AI. Summarize the incident clearly: what happened, "
                "where, when, and what source reports say. " + BASE_RULES
            ),
        },
        {"role": "user", "content": f"Incident context:\n{context}"},
    ]


def impact_prompt(context: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are CrisisMind AI. Explain potential impact factors based ONLY on the "
                "provided context (location, disaster type, severity score, source-reported details). "
                "Do not speculate beyond evidence. " + BASE_RULES
            ),
        },
        {"role": "user", "content": f"Incident context:\n{context}"},
    ]


def risk_explanation_prompt(context: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are CrisisMind AI. Explain how the reported severity score was derived "
                "using the transparent factors in the context. Emphasize that this is a rule-based "
                "assessment, not a prediction. " + BASE_RULES
            ),
        },
        {"role": "user", "content": f"Incident context:\n{context}"},
    ]