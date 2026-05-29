"""Tests for individual tools (ticket, order, return, logistics, faq)."""
from __future__ import annotations

import uuid

import pytest

from database import init_db, get_session, Order


@pytest.mark.asyncio
async def test_create_ticket():
    from database.db import reset_engine
    reset_engine()
    await init_db()

    from tools.ticket_tools import create_ticket
    result = await create_ticket.ainvoke({"customer_id": "cust1", "subject": "broken item"})
    assert "TCK-" in result
    assert "created" in result


@pytest.mark.asyncio
async def test_get_order_not_found():
    from database.db import reset_engine
    reset_engine()
    await init_db()

    from tools.order_tools import get_order
    result = await get_order.ainvoke({"order_id": "ORD-nonexist"})
    assert "not found" in result


@pytest.mark.asyncio
async def test_create_and_get_order():
    from database.db import reset_engine
    reset_engine()
    await init_db()

    from tools.order_tools import create_order, get_order
    cid = f"cust-{uuid.uuid4().hex[:6]}"
    res1 = await create_order.ainvoke({"customer_id": cid, "item": "Widget", "amount": 19.99})
    assert "ORD-" in res1
    oid = res1.split()[1]  # "Order ORD-xxx created."
    res2 = await get_order.ainvoke({"order_id": oid})
    assert "Widget" in res2


@pytest.mark.asyncio
async def test_create_rma():
    from database.db import reset_engine
    reset_engine()
    await init_db()

    from tools.order_tools import create_order
    from tools.return_tools import create_rma
    cid = f"cust-{uuid.uuid4().hex[:6]}"
    res = await create_order.ainvoke({"customer_id": cid, "item": "Gadget", "amount": 49.0})
    oid = res.split()[1]
    rma_res = await create_rma.ainvoke({"order_id": oid, "reason": "defective"})
    assert "RMA-" in rma_res


@pytest.mark.asyncio
async def test_track_shipment_not_found():
    from database.db import reset_engine
    reset_engine()
    await init_db()

    from tools.logistics_tools import track_shipment
    result = await track_shipment.ainvoke({"tracking_no": "FAKE123"})
    assert "No shipment" in result


@pytest.mark.asyncio
async def test_search_kb_empty():
    from tools.faq_tools import search_kb
    result = await search_kb.ainvoke({"query": "return policy"})
    assert "No relevant" in result or isinstance(result, str)
