"""FAQ / Knowledge-base agent."""
from agents.base import build_react_agent
from tools.faq_tools import FAQ_TOOLS

SYSTEM = (
    "You are the FAQ Agent. You answer common customer questions by searching "
    "the knowledge base. Quote relevant articles and keep answers concise."
)

faq_agent = build_react_agent("faq", FAQ_TOOLS, SYSTEM)
