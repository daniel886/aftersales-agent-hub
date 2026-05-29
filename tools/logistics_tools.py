"""Logistics tools: shipment tracking, ETA."""
from __future__ import annotations

import uuid
from datetime import datetime, timedelta

from langchain_core.tools import tool
from sqlalchemy import select

from database import Shipment, get_session


@tool
async def track_shipment(tracking_no: str) -> str:
    """Track a shipment by tracking number."""
    async with get_session() as s:
        stmt = select(Shipment).where(Shipment.tracking_no == tracking_no).limit(1)
        row = (await s.execute(stmt)).scalars().first()
    if not row:
        return f"No shipment found for tracking number {tracking_no}."
    eta_str = row.eta.strftime("%Y-%m-%d") if row.eta else "unknown"
    return f"Shipment {row.id}: carrier={row.carrier} | status={row.status} | ETA={eta_str}"


@tool
async def track_by_order(order_id: str) -> str:
    """Get shipment status for an order."""
    async with get_session() as s:
        stmt = select(Shipment).where(Shipment.order_id == order_id)
        rows = (await s.execute(stmt)).scalars().all()
    if not rows:
        return f"No shipments for order {order_id}."
    lines = []
    for sh in rows:
        eta_str = sh.eta.strftime("%Y-%m-%d") if sh.eta else "?"
        lines.append(f"- {sh.tracking_no} ({sh.carrier}): {sh.status}, ETA {eta_str}")
    return "\n".join(lines)


@tool
async def estimate_delivery(order_id: str) -> str:
    """Estimate delivery date based on current logistics data."""
    async with get_session() as s:
        stmt = select(Shipment).where(Shipment.order_id == order_id).limit(1)
        sh = (await s.execute(stmt)).scalars().first()
    if not sh:
        return "No logistics info available for this order."
    if sh.eta:
        return f"Estimated delivery: {sh.eta.strftime('%Y-%m-%d')}"
    return "ETA not yet available; please check back later."


@tool
async def create_shipment(order_id: str, carrier: str = "UPS", tracking_no: str = "", days_to_deliver: int = 5) -> str:
    """Register a shipment for an order (admin / seed tool)."""
    sid = f"SHP-{uuid.uuid4().hex[:10]}"
    trk = tracking_no or f"TRK{uuid.uuid4().hex[:12].upper()}"
    async with get_session() as s:
        s.add(Shipment(
            id=sid, order_id=order_id, carrier=carrier,
            tracking_no=trk, status="in_transit",
            eta=datetime.utcnow() + timedelta(days=days_to_deliver),
        ))
        await s.commit()
    return f"Shipment {sid} registered (tracking={trk}, ETA=+{days_to_deliver}d)."


LOGISTICS_TOOLS = [track_shipment, track_by_order, estimate_delivery, create_shipment]
