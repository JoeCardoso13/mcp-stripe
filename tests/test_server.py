"""Tests for Stripe MCP Server tools.

FastMCP wraps @mcp.tool() functions as FunctionTool objects, so we test
the underlying functions via .fn attribute.
"""

from unittest.mock import AsyncMock, patch

import pytest

from mcp_stripe.api_client import StripeAPIError
from mcp_stripe.server import (
    create_customer,
    create_invoice,
    create_payment_link,
    create_product,
    get_balance,
    get_customer,
    list_customers,
    list_invoices,
    list_payment_intents,
    list_products,
    list_subscriptions,
    send_invoice,
)


@pytest.fixture
def mock_client():
    """Create a mock Stripe API client."""
    client = AsyncMock()
    client.list_customers = AsyncMock(
        return_value={
            "object": "list",
            "data": [{"id": "cus_1", "name": "Alice"}, {"id": "cus_2", "name": "Bob"}],
            "has_more": False,
        }
    )
    client.get_customer = AsyncMock(
        return_value={"id": "cus_1", "name": "Alice", "email": "alice@example.com"}
    )
    client.create_customer = AsyncMock(
        return_value={"id": "cus_3", "name": "Charlie", "email": "charlie@example.com"}
    )
    client.list_invoices = AsyncMock(
        return_value={
            "object": "list",
            "data": [{"id": "in_1", "status": "open"}],
            "has_more": False,
        }
    )
    client.create_invoice = AsyncMock(
        return_value={"id": "in_2", "status": "draft", "customer": "cus_1"}
    )
    client.finalize_invoice = AsyncMock(return_value={"id": "in_2", "status": "open"})
    client.send_invoice = AsyncMock(return_value={"id": "in_2", "status": "open"})
    client.list_subscriptions = AsyncMock(
        return_value={
            "object": "list",
            "data": [{"id": "sub_1", "status": "active"}],
            "has_more": False,
        }
    )
    client.list_products = AsyncMock(
        return_value={
            "object": "list",
            "data": [{"id": "prod_1", "name": "Plan"}],
            "has_more": False,
        }
    )
    client.create_product = AsyncMock(return_value={"id": "prod_2", "name": "New Product"})
    client.list_prices = AsyncMock(
        return_value={
            "object": "list",
            "data": [{"id": "price_1", "unit_amount": 1000}],
            "has_more": False,
        }
    )
    client.create_price = AsyncMock(
        return_value={"id": "price_2", "unit_amount": 2000, "currency": "usd"}
    )
    client.list_payment_intents = AsyncMock(
        return_value={"object": "list", "data": [{"id": "pi_1", "amount": 5000}], "has_more": False}
    )
    client.get_balance = AsyncMock(
        return_value={
            "object": "balance",
            "available": [{"amount": 100000, "currency": "usd"}],
            "pending": [{"amount": 5000, "currency": "usd"}],
        }
    )
    client.create_payment_link = AsyncMock(
        return_value={"id": "plink_1", "url": "https://buy.stripe.com/test_abc"}
    )
    return client


@pytest.mark.asyncio
async def test_list_customers(mock_client):
    """Test list_customers tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await list_customers.fn(limit=10)
        assert len(result["data"]) == 2
        mock_client.list_customers.assert_called_once_with(
            limit=10, starting_after=None, email=None
        )


@pytest.mark.asyncio
async def test_get_customer(mock_client):
    """Test get_customer tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await get_customer.fn(customer_id="cus_1")
        assert result["id"] == "cus_1"
        mock_client.get_customer.assert_called_once_with("cus_1")


@pytest.mark.asyncio
async def test_create_customer(mock_client):
    """Test create_customer tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await create_customer.fn(name="Charlie", email="charlie@example.com")
        assert result["id"] == "cus_3"
        mock_client.create_customer.assert_called_once_with(
            name="Charlie", email="charlie@example.com", phone=None, description=None
        )


@pytest.mark.asyncio
async def test_list_invoices(mock_client):
    """Test list_invoices tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await list_invoices.fn(customer="cus_1")
        assert len(result["data"]) == 1
        mock_client.list_invoices.assert_called_once()


@pytest.mark.asyncio
async def test_create_invoice(mock_client):
    """Test create_invoice tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await create_invoice.fn(customer="cus_1")
        assert result["status"] == "draft"
        mock_client.create_invoice.assert_called_once()


@pytest.mark.asyncio
async def test_send_invoice(mock_client):
    """Test send_invoice tool finalizes then sends."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await send_invoice.fn(invoice_id="in_2")
        assert result["id"] == "in_2"
        mock_client.finalize_invoice.assert_called_once_with("in_2")
        mock_client.send_invoice.assert_called_once_with("in_2")


@pytest.mark.asyncio
async def test_list_subscriptions(mock_client):
    """Test list_subscriptions tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await list_subscriptions.fn(status="active")
        assert len(result["data"]) == 1


@pytest.mark.asyncio
async def test_list_products(mock_client):
    """Test list_products tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await list_products.fn()
        assert len(result["data"]) == 1


@pytest.mark.asyncio
async def test_create_product(mock_client):
    """Test create_product tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await create_product.fn(name="New Product")
        assert result["id"] == "prod_2"


@pytest.mark.asyncio
async def test_list_payment_intents(mock_client):
    """Test list_payment_intents tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await list_payment_intents.fn()
        assert len(result["data"]) == 1


@pytest.mark.asyncio
async def test_get_balance(mock_client):
    """Test get_balance tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await get_balance.fn()
        assert result["object"] == "balance"
        assert len(result["available"]) == 1


@pytest.mark.asyncio
async def test_create_payment_link(mock_client):
    """Test create_payment_link tool."""
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        result = await create_payment_link.fn(price="price_1")
        assert "url" in result
        mock_client.create_payment_link.assert_called_once_with(price="price_1", quantity=1)


@pytest.mark.asyncio
async def test_api_error_handling(mock_client):
    """Test that API errors propagate correctly."""
    mock_client.list_customers = AsyncMock(side_effect=StripeAPIError(401, "Invalid API key"))
    with patch("mcp_stripe.server.get_client", return_value=mock_client):
        with pytest.raises(StripeAPIError):
            await list_customers.fn()
