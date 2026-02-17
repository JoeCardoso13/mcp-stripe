"""Stripe MCP Server - FastMCP Implementation."""

import logging
import os
import sys

from fastmcp import Context, FastMCP
from starlette.requests import Request
from starlette.responses import JSONResponse

from mcp_stripe.api_client import StripeAPIError, StripeClient

# Logging setup - all logs to stderr (stdout is reserved for JSON-RPC)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("mcp_stripe")

logger.info("Stripe server module loading...")

# Create MCP server
mcp = FastMCP("Stripe")

# Global client instance (lazy initialization)
_client: StripeClient | None = None


def get_client(ctx: Context | None = None) -> StripeClient:
    """Get or create the Stripe API client instance."""
    global _client
    if _client is None:
        api_key = os.environ.get("STRIPE_API_KEY")
        if not api_key:
            msg = "STRIPE_API_KEY environment variable is required"
            if ctx:
                ctx.error(msg)
            raise ValueError(msg)
        _client = StripeClient(api_key=api_key)
    return _client


# Health endpoint for HTTP transport
@mcp.custom_route("/health", methods=["GET"])
async def health_check(request: Request) -> JSONResponse:
    """Health check endpoint for monitoring."""
    return JSONResponse({"status": "healthy", "service": "mcp-stripe"})


# ============================================================================
# Customer Tools
# ============================================================================


@mcp.tool()
async def list_customers(
    limit: int = 10,
    starting_after: str | None = None,
    email: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """List customers from Stripe.

    Args:
        limit: Maximum number of customers to return (1-100, default 10)
        starting_after: Cursor for pagination (customer ID to start after)
        email: Filter by exact email address
        ctx: MCP context

    Returns:
        List response with customer objects and pagination info
    """
    client = get_client(ctx)
    try:
        return await client.list_customers(limit=limit, starting_after=starting_after, email=email)
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


@mcp.tool()
async def get_customer(
    customer_id: str,
    ctx: Context | None = None,
) -> dict:
    """Retrieve a single customer by ID.

    Args:
        customer_id: The Stripe customer ID (e.g. cus_xxx)
        ctx: MCP context

    Returns:
        Customer object
    """
    client = get_client(ctx)
    try:
        return await client.get_customer(customer_id)
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


@mcp.tool()
async def create_customer(
    name: str | None = None,
    email: str | None = None,
    phone: str | None = None,
    description: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """Create a new customer in Stripe.

    Args:
        name: Full name or business name
        email: Email address
        phone: Phone number
        description: Description or notes
        ctx: MCP context

    Returns:
        Created customer object
    """
    client = get_client(ctx)
    try:
        return await client.create_customer(
            name=name, email=email, phone=phone, description=description
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Invoice Tools
# ============================================================================


@mcp.tool()
async def list_invoices(
    limit: int = 10,
    starting_after: str | None = None,
    customer: str | None = None,
    status: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """List invoices from Stripe.

    Args:
        limit: Maximum number of invoices to return (1-100, default 10)
        starting_after: Cursor for pagination (invoice ID to start after)
        customer: Filter by customer ID
        status: Filter by status (draft, open, paid, uncollectible, void)
        ctx: MCP context

    Returns:
        List response with invoice objects and pagination info
    """
    client = get_client(ctx)
    try:
        return await client.list_invoices(
            limit=limit, starting_after=starting_after, customer=customer, status=status
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


@mcp.tool()
async def create_invoice(
    customer: str,
    collection_method: str = "send_invoice",
    days_until_due: int = 30,
    description: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """Create a draft invoice for a customer.

    Args:
        customer: Customer ID to invoice
        collection_method: How to collect payment (send_invoice or charge_automatically)
        days_until_due: Days until the invoice is due (default 30, used with send_invoice)
        description: Invoice description
        ctx: MCP context

    Returns:
        Created invoice object (in draft status)
    """
    client = get_client(ctx)
    try:
        return await client.create_invoice(
            customer=customer,
            collection_method=collection_method,
            days_until_due=days_until_due,
            description=description,
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


@mcp.tool()
async def send_invoice(
    invoice_id: str,
    ctx: Context | None = None,
) -> dict:
    """Finalize and send an invoice to the customer.

    Args:
        invoice_id: The invoice ID to send (e.g. in_xxx)
        ctx: MCP context

    Returns:
        Updated invoice object
    """
    client = get_client(ctx)
    try:
        # Finalize first, then send
        await client.finalize_invoice(invoice_id)
        return await client.send_invoice(invoice_id)
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Subscription Tools
# ============================================================================


@mcp.tool()
async def list_subscriptions(
    limit: int = 10,
    starting_after: str | None = None,
    customer: str | None = None,
    status: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """List subscriptions from Stripe.

    Args:
        limit: Maximum number of subscriptions to return (1-100, default 10)
        starting_after: Cursor for pagination (subscription ID to start after)
        customer: Filter by customer ID
        status: Filter by status (active, past_due, canceled, etc.)
        ctx: MCP context

    Returns:
        List response with subscription objects and pagination info
    """
    client = get_client(ctx)
    try:
        return await client.list_subscriptions(
            limit=limit, starting_after=starting_after, customer=customer, status=status
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Product Tools
# ============================================================================


@mcp.tool()
async def list_products(
    limit: int = 10,
    starting_after: str | None = None,
    active: bool | None = None,
    ctx: Context | None = None,
) -> dict:
    """List products from Stripe.

    Args:
        limit: Maximum number of products to return (1-100, default 10)
        starting_after: Cursor for pagination (product ID to start after)
        active: Filter by active status
        ctx: MCP context

    Returns:
        List response with product objects and pagination info
    """
    client = get_client(ctx)
    try:
        return await client.list_products(limit=limit, starting_after=starting_after, active=active)
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


@mcp.tool()
async def create_product(
    name: str,
    description: str | None = None,
    active: bool = True,
    ctx: Context | None = None,
) -> dict:
    """Create a new product in Stripe.

    Args:
        name: Product name
        description: Product description
        active: Whether the product is available for purchase (default True)
        ctx: MCP context

    Returns:
        Created product object
    """
    client = get_client(ctx)
    try:
        return await client.create_product(name=name, description=description, active=active)
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Price Tools
# ============================================================================


@mcp.tool()
async def list_prices(
    limit: int = 10,
    starting_after: str | None = None,
    product: str | None = None,
    active: bool | None = None,
    ctx: Context | None = None,
) -> dict:
    """List prices from Stripe.

    Args:
        limit: Maximum number of prices to return (1-100, default 10)
        starting_after: Cursor for pagination (price ID to start after)
        product: Filter by product ID
        active: Filter by active status
        ctx: MCP context

    Returns:
        List response with price objects and pagination info
    """
    client = get_client(ctx)
    try:
        return await client.list_prices(
            limit=limit, starting_after=starting_after, product=product, active=active
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


@mcp.tool()
async def create_price(
    product: str,
    unit_amount: int,
    currency: str = "usd",
    recurring_interval: str | None = None,
    nickname: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """Create a new price for a product.

    Args:
        product: Product ID to attach this price to
        unit_amount: Price amount in cents (e.g. 1000 for $10.00)
        currency: Three-letter ISO currency code (default usd)
        recurring_interval: Billing interval for subscriptions (day, week, month, year). Omit for one-time prices.
        nickname: A brief human-readable label for the price
        ctx: MCP context

    Returns:
        Created price object
    """
    client = get_client(ctx)
    try:
        return await client.create_price(
            product=product,
            unit_amount=unit_amount,
            currency=currency,
            recurring_interval=recurring_interval,
            nickname=nickname,
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Payment Intent Tools
# ============================================================================


@mcp.tool()
async def list_payment_intents(
    limit: int = 10,
    starting_after: str | None = None,
    customer: str | None = None,
    ctx: Context | None = None,
) -> dict:
    """List payment intents from Stripe.

    Args:
        limit: Maximum number of payment intents to return (1-100, default 10)
        starting_after: Cursor for pagination (payment intent ID to start after)
        customer: Filter by customer ID
        ctx: MCP context

    Returns:
        List response with payment intent objects and pagination info
    """
    client = get_client(ctx)
    try:
        return await client.list_payment_intents(
            limit=limit, starting_after=starting_after, customer=customer
        )
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Balance Tools
# ============================================================================


@mcp.tool()
async def get_balance(
    ctx: Context | None = None,
) -> dict:
    """Retrieve the current Stripe account balance.

    Args:
        ctx: MCP context

    Returns:
        Balance object with available and pending amounts by currency
    """
    client = get_client(ctx)
    try:
        return await client.get_balance()
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Payment Link Tools
# ============================================================================


@mcp.tool()
async def create_payment_link(
    price: str,
    quantity: int = 1,
    ctx: Context | None = None,
) -> dict:
    """Create a shareable payment link.

    Args:
        price: Price ID for the line item
        quantity: Quantity of the item (default 1)
        ctx: MCP context

    Returns:
        Payment link object with the shareable URL
    """
    client = get_client(ctx)
    try:
        return await client.create_payment_link(price=price, quantity=quantity)
    except StripeAPIError as e:
        if ctx:
            ctx.error(f"Stripe API error: {e.message}")
        raise


# ============================================================================
# Entrypoints
# ============================================================================

# ASGI app for HTTP deployment (uvicorn mcp_stripe.server:app)
app = mcp.http_app()

# Stdio entrypoint for Claude Desktop / mpak
if __name__ == "__main__":
    logger.info("Running in stdio mode")
    mcp.run()
