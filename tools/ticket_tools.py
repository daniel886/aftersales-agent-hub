"""Ticket tools: create / update / list / close / escalate."""
from __future__ import annotations

import uuid
from datetime import datetime

from langchain_core.tools import tool
from sqlalchemy import select

from database import Ticket, get_session


@tool
async def create_ticket(customer_id: str, subject: str, body: str = "", priority: str = "normal") -> str:
    """Create a new support ticket. Returns the ticket id."""
    tid = f"TCK-{uuid.uuid4().hex[:10]}"
    async with get_session() as s:
        s.add(Ticket(
            id=tid, customer_id=customer_id, subject=subject, body=body,
            priority=priority, status="open",
        ))
        await s.commit()
    return f"Ticket {tid} created (priority={priority})."


@tool
async def list_tickets(customer_id: str, status: str = "open") -> str:
    """List tickets for a customer; status can be open / closed / all."""
    async with get_session() as s:
        stmt = select(Ticket).where(Ticket.customer_id == customer_id)
        if status != "all":
            stmt = stmt.where(Ticket.status == status)
        rows = (await s.execute(stmt)).scalars().all()
    if not rows:
        return f"No {status} tickets for customer {customer_id}."
    return "\n".join(f"- {t.id}: {t.subject} [{t.status}, {t.priority}]" for t in rows)


@tool
async def close_ticket(ticket_id: str, resolution: str = "") -> str:
    """Close a ticket with optional resolution note."""
    async with get_session() as s:
        t = await s.get(Ticket, ticket_id)
        if not t:
            return f"Ticket {ticket_id} not found."
        t.status = "closed"
        t.updated_at = datetime.utcnow()
        if resolution:
            t.body = (t.body or "") + f"\n[resolution] {resolution}"
        await s.commit()
    return f"Ticket {ticket_id} closed."


@tool
async def escalate_ticket(ticket_id: str) -> str:
    """Bump a ticket priority to high."""
    async with get_session() as s:
        t = await s.get(Ticket, ticket_id)
        if not t:
            return f"Ticket {ticket_id} not found."
        t.priority = "high"
        t.updated_at = datetime.utcnow()
        await s.commit()
    return f"Ticket {ticket_id} escalated to high priority."


TICKET_TOOLS = [create_ticket, list_tickets, close_ticket, escalate_ticket]
