"""Order tools: lookup / list by customer / status."""
from __future__ import annotations

import uuid

from langchain_core.tools import tool
from sqlalchemy import select

from database import Order, get_session


@tool
async def get_order(order_id: str) -> str:
    """Look up a single order by id."""
    async with get_session() as s:
        o = await s.get(Order, order_id)
    if not o:
        return f"Order {order_id} not found."
    return f"Order {o.id}: {o.item} | amount=${o.amount:.2f} | status={o.status}"


@tool
async def list_orders_by_customer(customer_id: str, limit: int = 5) -> str:
    """List recent orders for a customer."""
    async with get_session() as s:
        stmt = select(Order).where(Order.customer_id == customer_id).limit(limit)
        rows = (await s.execute(stmt)).scalars().all()
    if not rows:
        return f"No orders for {customer_id}."
    return "\n".join(f"- {o.id}: {o.item} (${o.amount:.2f}, {o.status})" for o in rows)


@tool
async def create_order(customer_id: str, item: str, amount: float) -> str:
    """Seed a sample order (admin / test util). Returns the order id."""
    oid = f"ORD-{uuid.uuid4().hex[:10]}"
    async with get_session() as s:
        s.add(Order(id=oid, customer_id=customer_id, item=item, amount=amount))
        await s.commit()
    return f"Order {oid} created."


ORDER_TOOLS = [get_order, list_orders_by_customer, create_order]
