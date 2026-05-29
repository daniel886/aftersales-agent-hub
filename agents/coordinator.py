"""Coordinator: LLM-based routing with keyword fallback."""
from __future__ import annotations

import json
import re
from typing import List

from langchain_openai import ChatOpenAI

from config import logger, settings


# ─── Keyword dictionary (English, informal triggers) ───────────────────────
_KEYWORDS: dict[str, list[str]] = {
    "ticket": [
        "ticket", "complaint", "issue", "problem", "bug", "support",
        "help me", "agent", "escalate", "case", "incident", "raise a ticket",
        "open a case", "report a problem",
    ],
    "order": [
        "order", "purchase", "bought", "my order", "order status",
        "where is my order", "receipt", "invoice", "billing", "paid",
        "transaction",
    ],
    "return": [
        "return", "refund", "exchange", "rma", "send back", "replace",
        "defective", "broken", "damaged", "warranty claim", "money back",
        "send it back", "wrong item",
    ],
    "logistics": [
        "shipping", "tracking", "package", "delivery", "courier",
        "where is my package", "when will it arrive", "carrier",
        "ups", "fedex", "dhl", "in transit", "shipment", "eta",
    ],
    "faq": [
        "how do i", "faq", "question", "policy", "warranty", "terms",
        "how to", "what is", "guide", "instructions", "documentation",
        "help page", "knowledge base",
    ],
}


def _keyword_route(user_input: str) -> List[str]:
    text = user_input.lower()
    scores: dict[str, int] = {}
    for agent, kws in _KEYWORDS.items():
        for kw in kws:
            if kw in text:
                scores[agent] = scores.get(agent, 0) + 1
    if not scores:
        return ["general"]
    top = max(scores.values())
    return [a for a, s in scores.items() if s == top]


async def route(user_input: str) -> List[str]:
    """Route user input to one or more specialist agents."""
    # Attempt LLM-based routing first
    try:
        llm = ChatOpenAI(
            model=settings.OPENAI_MODEL,
            temperature=0,
            api_key=settings.OPENAI_API_KEY or "none",
            **({"base_url": settings.OPENAI_BASE_URL} if settings.OPENAI_BASE_URL else {}),
        )
        msg = await llm.ainvoke(
            f"""You are a routing classifier for a customer-service system.
Given the user message, return a JSON object:
{{"agents": [<list of agent names to handle this>], "reason": "<brief reasoning>"}}

Valid agent names: ticket, order, return, logistics, faq.
If none match, use "general".

User message: "{user_input}"
"""
        )
        data = json.loads(msg.content)
        agents = data.get("agents", ["general"])
        if isinstance(agents, list) and all(isinstance(a, str) for a in agents):
            return agents
    except Exception as exc:  # noqa: BLE001
        logger.debug("LLM routing failed ({}), falling back to keywords", type(exc).__name__)

    # Keyword fallback
    return _keyword_route(user_input)
