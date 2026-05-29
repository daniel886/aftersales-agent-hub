"""Return / RMA tools."""
from __future__ import annotations

import uuid

from langchain_core.tools import tool
from sqlalchemy import select

from database import RMA, Order, get_session


@tool
async def create_rma(order_id: str, reason: str, action: str = "refund") -> str:
    """Open an RMA (return-merchandise-authorization). action ∈ refund | exchange | repair."""
    async with get_session() as s:
        o = await s.get(Order, order_id)
        if not o:
            return f"Cannot open RMA: order {order_id} not found."
        rid = f"RMA-{uuid.uuid4().hex[:10]}"
        s.add(RMA(id=rid, order_id=order_id, reason=reason, action=action, status="pending"))
        await s.commit()
    return f"RMA {rid} created for order {order_id} (action={action})."


@tool
async def get_rma_status(rma_id: str) -> str:
    """Look up the status of an RMA case."""
    async with get_session() as s:
        r = await s.get(RMA, rma_id)
    if not r:
        return f"RMA {rma_id} not found."
    return f"RMA {r.id}: order={r.order_id} | action={r.action} | status={r.status}"


@tool
async def approve_rma(rma_id: str) -> str:
    """Approve a pending RMA."""
    async with get_session() as s:
        r = await s.get(RMA, rma_id)
        if not r:
            return f"RMA {rma_id} not found."
        r.status = "approved"
        await s.commit()
    return f"RMA {rma_id} approved."


@tool
async def reject_rma(rma_id: str, reason: str = "") -> str:
    """Reject a pending RMA."""
    async with get_session() as s:
        r = await s.get(RMA, rma_id)
        if not r:
            return f"RMA {rma_id} not found."
        r.status = "rejected"
        if reason:
            r.reason = (r.reason or "") + f"\n[rejected] {reason}"
        await s.commit()
    return f"RMA {rma_id} rejected."


RETURN_TOOLS = [create_rma, get_rma_status, approve_rma, reject_rma]
