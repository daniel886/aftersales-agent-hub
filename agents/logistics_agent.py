"""Logistics / shipping agent."""
from agents.base import build_react_agent
from tools.logistics_tools import LOGISTICS_TOOLS

SYSTEM = (
    "You are the Logistics Agent. You help customers track packages, check "
    "delivery estimates, and get carrier information. Keep answers factual."
)

logistics_agent = build_react_agent("logistics", LOGISTICS_TOOLS, SYSTEM)
