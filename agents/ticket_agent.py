"""Ticket support agent."""
from agents.base import build_react_agent
from tools.ticket_tools import TICKET_TOOLS

SYSTEM = (
    "You are the Ticket Agent. You help customers create, track, close and "
    "escalate support tickets. Be concise and empathetic."
)

ticket_agent = build_react_agent("ticket", TICKET_TOOLS, SYSTEM)
