"""Order lookup agent."""
from agents.base import build_react_agent
from tools.order_tools import ORDER_TOOLS

SYSTEM = (
    "You are the Order Agent. You help customers look up orders, check "
    "statuses, and review their purchase history. Be clear and helpful."
)

order_agent = build_react_agent("order", ORDER_TOOLS, SYSTEM)
