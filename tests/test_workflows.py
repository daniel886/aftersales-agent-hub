"""Tests for the LangGraph workflow."""
from __future__ import annotations

import pytest

from workflows.graph import AssistantWorkflow


@pytest.mark.asyncio
async def test_workflow_ticket_route():
    from database.db import reset_engine
    reset_engine()
    from database import init_db
    await init_db()

    AssistantWorkflow.reset()
    wf = await AssistantWorkflow.instance()
    reply = await wf.run(user_key="test:wf1", user_input="I want to open a support ticket for a broken screen")
    assert isinstance(reply, str)
    assert len(reply) > 0


@pytest.mark.asyncio
async def test_workflow_general_chat_fallback():
    """When LLM key is fake, general chat returns graceful fallback."""
    from database.db import reset_engine
    reset_engine()
    from database import init_db
    await init_db()

    AssistantWorkflow.reset()
    wf = await AssistantWorkflow.instance()
    # "Hello" routes to general → LLM call → fails with fake key → fallback
    reply = await wf.run(user_key="test:wf2", user_input="Hello there")
    assert isinstance(reply, str)
    assert len(reply) > 0
    # Should contain either a real answer or the fallback message
    assert "sorry" in reply.lower() or "hello" in reply.lower() or "Error" in reply
