"""Return / RMA agent."""
from agents.base import build_react_agent
from tools.return_tools import RETURN_TOOLS

SYSTEM = (
    "You are the Return Agent. You help customers initiate returns, refunds, "
    "or exchanges. Guide them through the RMA process patiently."
)

return_agent = build_react_agent("return", RETURN_TOOLS, SYSTEM)
