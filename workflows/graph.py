"""LangGraph 4-node supervisor workflow: memory_lookup -> router -> dispatch -> aggregate."""
from __future__ import annotations

import asyncio
from typing import Any, Dict, List, TypedDict

from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, END

from config import logger, settings
from memory import short_term_memory, long_term_memory
from agents.coordinator import route


# ─── State ──────────────────────────────────────────────────────────────
class State(TypedDict):
    user_key: str
    user_input: str
    memory_hits: List[str]
    chosen_agents: List[str]
    agent_outputs: Dict[str, str]
    final: str


# ─── Node implementations ──────────────────────────────────────────────
async def memory_lookup(state: State) -> dict:
    hits = long_term_memory.search(user_key=state["user_key"], query=state["user_input"])
    return {"memory_hits": hits}


async def router_node(state: State) -> dict:
    chosen = await route(state["user_input"])
    logger.info("Router chose: {}", chosen)
    return {"chosen_agents": chosen}


async def _run_agent(agent_name: str, user_input: str) -> tuple[str, str]:
    """Run a single specialist agent; returns (name, output)."""
    try:
        # Lazy-import agent executors to avoid circular init
        if agent_name == "ticket":
            from agents.ticket_agent import ticket_agent as executor
        elif agent_name == "order":
            from agents.order_agent import order_agent as executor
        elif agent_name == "return":
            from agents.return_agent import return_agent as executor
        elif agent_name == "logistics":
            from agents.logistics_agent import logistics_agent as executor
        elif agent_name == "faq":
            from agents.faq_agent import faq_agent as executor
        else:
            return agent_name, ""
        result = await executor.ainvoke({"input": user_input})
        return agent_name, result.get("output", "")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Agent {} failed: {}", agent_name, exc)
        return agent_name, f"❌ Agent {agent_name} encountered an error, please try later."


async def dispatch_node(state: State) -> dict:
    agents = [a for a in state["chosen_agents"] if a != "general"]
    if not agents:
        return {"agent_outputs": {}}
    tasks = [_run_agent(name, state["user_input"]) for name in agents]
    results = await asyncio.gather(*tasks, return_exceptions=False)
    return {"agent_outputs": dict(results)}


async def aggregate_node(state: State) -> dict:
    outputs = state.get("agent_outputs", {})
    if outputs:
        # Concatenate agent outputs
        parts = [f"**[{name}]** {txt}" for name, txt in outputs.items() if txt]
        final = "\n\n".join(parts) if parts else "No results from specialist agents."
    else:
        # General chat — call LLM directly
        try:
            llm = ChatOpenAI(
                model=settings.OPENAI_MODEL,
                temperature=0.7,
                api_key=settings.OPENAI_API_KEY or "none",
                **({"base_url": settings.OPENAI_BASE_URL} if settings.OPENAI_BASE_URL else {}),
            )
            history = short_term_memory.history(state["user_key"])
            from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
            msgs = [SystemMessage(content=(
                "You are a friendly customer support assistant for an e-commerce company. "
                "Help users with general inquiries. Be concise and helpful."
            ))]
            for role, txt in history[-6:]:
                msgs.append(HumanMessage(content=txt) if role == "user" else AIMessage(content=txt))
            msgs.append(HumanMessage(content=state["user_input"]))
            resp = await llm.ainvoke(msgs)
            final = str(resp.content)
        except Exception as exc:  # noqa: BLE001
            logger.exception("General-chat LLM call failed")
            final = (
                "Sorry, I'm unable to reach the language model right now "
                "(possible API key or network issue).\n"
                "In the meantime, try a specific command such as:\n"
                "• \"I want to return my order ORD-123\" (returns)\n"
                "• \"Track my package TRK456\" (logistics)\n"
                "• \"Open a support ticket for X\" (ticket)\n"
                f"\n(Error: {type(exc).__name__})"
            )

    # Save to memory
    short_term_memory.append(state["user_key"], "user", state["user_input"])
    short_term_memory.append(state["user_key"], "assistant", final)
    return {"final": final}


# ─── Graph wiring ──────────────────────────────────────────────────────
def _build_graph():
    g = StateGraph(State)
    g.add_node("memory_lookup", memory_lookup)
    g.add_node("router", router_node)
    g.add_node("dispatch", dispatch_node)
    g.add_node("aggregate", aggregate_node)
    g.set_entry_point("memory_lookup")
    g.add_edge("memory_lookup", "router")
    g.add_edge("router", "dispatch")
    g.add_edge("dispatch", "aggregate")
    g.add_edge("aggregate", END)
    return g.compile()


class AssistantWorkflow:
    _instance: "AssistantWorkflow | None" = None
    _graph: Any = None

    def __init__(self):
        self._graph = _build_graph()

    @classmethod
    async def instance(cls) -> "AssistantWorkflow":
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @classmethod
    def reset(cls):
        cls._instance = None

    async def run(self, user_key: str, user_input: str) -> str:
        state: State = {
            "user_key": user_key,
            "user_input": user_input,
            "memory_hits": [],
            "chosen_agents": [],
            "agent_outputs": {},
            "final": "",
        }
        result = await self._graph.ainvoke(state)
        return result.get("final", "No response.")
