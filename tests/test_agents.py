"""Tests for coordinator keyword routing."""
from __future__ import annotations

import pytest

from agents.coordinator import _keyword_route


def test_ticket_routing():
    result = _keyword_route("I have a problem with my order, open a ticket")
    assert "ticket" in result


def test_order_routing():
    result = _keyword_route("where is my order ORD-123?")
    assert "order" in result


def test_return_routing():
    result = _keyword_route("I want to return this item, it's defective")
    assert "return" in result


def test_logistics_routing():
    result = _keyword_route("Where is my package? The tracking number is TRK999")
    assert "logistics" in result


def test_faq_routing():
    result = _keyword_route("What is your return policy?")
    assert "faq" in result


def test_general_fallback():
    result = _keyword_route("hello there, nice weather today")
    assert result == ["general"]
