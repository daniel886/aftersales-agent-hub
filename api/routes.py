"""HTTP API routes for the assistant hub."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from fastapi import APIRouter
from pydantic import BaseModel, Field

from config import logger
from memory.short_term import short_term_memory
from workflows.graph import AssistantWorkflow

router = APIRouter()


class ChatRequest(BaseModel):
    user_key: str = Field(..., description="Format: platform:external_id, e.g. web:alice")
    message: str = Field(..., min_length=1)


class ChatResponse(BaseModel):
    user_key: str
    reply: str
    timestamp: datetime


@router.get("/health", tags=["meta"])
async def health() -> dict[str, Any]:
    return {"status": "ok", "service": "aftersales-agent-hub"}


@router.post("/chat", response_model=ChatResponse, tags=["assistant"])
async def chat(req: ChatRequest) -> ChatResponse:
    try:
        wf = await AssistantWorkflow.instance()
        reply = await wf.run(user_key=req.user_key, user_input=req.message)
    except Exception as exc:  # noqa: BLE001
        logger.exception("/chat unrecoverable error")
        reply = (
            "Sorry, the service is temporarily unavailable. Please try again shortly. "
            f"(Error: {type(exc).__name__})"
        )
    return ChatResponse(user_key=req.user_key, reply=reply, timestamp=datetime.utcnow())


@router.post("/memory/reset", tags=["assistant"])
async def reset_memory(user_key: str) -> dict[str, str]:
    short_term_memory.clear(user_key)
    return {"status": "cleared", "user_key": user_key}
