"""Async HTTP client for Stripe API."""

import os
from typing import Any

import aiohttp
from aiohttp import ClientError


class StripeAPIError(Exception):
    """Exception raised for Stripe API errors."""

    def __init__(self, status: int, message: str, details: dict[str, Any] | None = None) -> None:
        self.status = status
        self.message = message
        self.details = details
        super().__init__(f"Stripe API Error {status}: {message}")


class StripeClient:
    """Async client for Stripe API."""

    BASE_URL = "https://api.stripe.com/v1"

    def __init__(
        self,
        api_key: str | None = None,
        timeout: float = 30.0,
    ) -> None:
        self.api_key = api_key or os.environ.get("STRIPE_API_KEY")
        if not self.api_key:
            raise ValueError("STRIPE_API_KEY is required")
        self.timeout = timeout
        self._session: aiohttp.ClientSession | None = None

    async def __aenter__(self) -> "StripeClient":
        await self._ensure_session()
        return self

    async def __aexit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        await self.close()

    async def _ensure_session(self) -> None:
        if not self._session:
            headers = {
                "User-Agent": "mcp-server-stripe/0.1.0",
                "Authorization": f"Bearer {self.api_key}",
            }
            self._session = aiohttp.ClientSession(
                headers=headers, timeout=aiohttp.ClientTimeout(total=self.timeout)
            )

    async def close(self) -> None:
        """Close the HTTP session."""
        if self._session:
            await self._session.close()
            self._session = None

    async def _request(
        self,
        method: str,
        path: str,
        params: dict[str, Any] | None = None,
        data: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make an HTTP request to the Stripe API.

        Stripe uses form-encoded bodies for POST requests and returns JSON.
        """
        await self._ensure_session()
        url = f"{self.BASE_URL}{path}"

        if params:
            params = {k: str(v) for k, v in params.items() if v is not None}

        try:
            if not self._session:
                raise RuntimeError("Session not initialized")

            kwargs: dict[str, Any] = {}
            if data is not None:
                # Stripe uses form-encoded POST bodies
                kwargs["data"] = {k: v for k, v in data.items() if v is not None}
            if params:
                kwargs["params"] = params

            async with self._session.request(method, url, **kwargs) as response:
                result = await response.json()

                if response.status >= 400:
                    error_msg = "Unknown error"
                    if isinstance(result, dict) and "error" in result:
                        error_obj = result["error"]
                        if isinstance(error_obj, dict):
                            error_msg = error_obj.get("message", str(error_obj))
                        else:
                            error_msg = str(error_obj)

                    raise StripeAPIError(response.status, error_msg, result)

                return result

        except ClientError as e:
            raise StripeAPIError(500, f"Network error: {str(e)}") from e

    # ========================================================================
    # Customers
    # ========================================================================

    async def list_customers(
        self,
        limit: int = 10,
        starting_after: str | None = None,
        email: str | None = None,
    ) -> dict[str, Any]:
        """List customers."""
        return await self._request(
            "GET",
            "/customers",
            params={"limit": limit, "starting_after": starting_after, "email": email},
        )

    async def get_customer(self, customer_id: str) -> dict[str, Any]:
        """Retrieve a customer by ID."""
        return await self._request("GET", f"/customers/{customer_id}")

    async def create_customer(
        self,
        name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        description: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Create a new customer."""
        data: dict[str, Any] = {}
        if name is not None:
            data["name"] = name
        if email is not None:
            data["email"] = email
        if phone is not None:
            data["phone"] = phone
        if description is not None:
            data["description"] = description
        if metadata:
            for k, v in metadata.items():
                data[f"metadata[{k}]"] = v
        return await self._request("POST", "/customers", data=data)

    # ========================================================================
    # Invoices
    # ========================================================================

    async def list_invoices(
        self,
        limit: int = 10,
        starting_after: str | None = None,
        customer: str | None = None,
        status: str | None = None,
    ) -> dict[str, Any]:
        """List invoices."""
        return await self._request(
            "GET",
            "/invoices",
            params={
                "limit": limit,
                "starting_after": starting_after,
                "customer": customer,
                "status": status,
            },
        )

    async def create_invoice(
        self,
        customer: str,
        collection_method: str = "send_invoice",
        days_until_due: int | None = 30,
        description: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Create a draft invoice."""
        data: dict[str, Any] = {
            "customer": customer,
            "collection_method": collection_method,
        }
        if collection_method == "send_invoice" and days_until_due is not None:
            data["days_until_due"] = str(days_until_due)
        if description is not None:
            data["description"] = description
        if metadata:
            for k, v in metadata.items():
                data[f"metadata[{k}]"] = v
        return await self._request("POST", "/invoices", data=data)

    async def finalize_invoice(self, invoice_id: str) -> dict[str, Any]:
        """Finalize a draft invoice."""
        return await self._request("POST", f"/invoices/{invoice_id}/finalize")

    async def send_invoice(self, invoice_id: str) -> dict[str, Any]:
        """Send an invoice."""
        return await self._request("POST", f"/invoices/{invoice_id}/send")

    # ========================================================================
    # Subscriptions
    # ========================================================================

    async def list_subscriptions(
        self,
        limit: int = 10,
        starting_after: str | None = None,
        customer: str | None = None,
        status: str | None = None,
    ) -> dict[str, Any]:
        """List subscriptions."""
        return await self._request(
            "GET",
            "/subscriptions",
            params={
                "limit": limit,
                "starting_after": starting_after,
                "customer": customer,
                "status": status,
            },
        )

    # ========================================================================
    # Products
    # ========================================================================

    async def list_products(
        self,
        limit: int = 10,
        starting_after: str | None = None,
        active: bool | None = None,
    ) -> dict[str, Any]:
        """List products."""
        return await self._request(
            "GET",
            "/products",
            params={"limit": limit, "starting_after": starting_after, "active": active},
        )

    async def create_product(
        self,
        name: str,
        description: str | None = None,
        active: bool = True,
        metadata: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Create a product."""
        data: dict[str, Any] = {"name": name, "active": str(active).lower()}
        if description is not None:
            data["description"] = description
        if metadata:
            for k, v in metadata.items():
                data[f"metadata[{k}]"] = v
        return await self._request("POST", "/products", data=data)

    # ========================================================================
    # Prices
    # ========================================================================

    async def list_prices(
        self,
        limit: int = 10,
        starting_after: str | None = None,
        product: str | None = None,
        active: bool | None = None,
    ) -> dict[str, Any]:
        """List prices."""
        return await self._request(
            "GET",
            "/prices",
            params={
                "limit": limit,
                "starting_after": starting_after,
                "product": product,
                "active": active,
            },
        )

    async def create_price(
        self,
        product: str,
        unit_amount: int,
        currency: str = "usd",
        recurring_interval: str | None = None,
        nickname: str | None = None,
        metadata: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Create a price for a product."""
        data: dict[str, Any] = {
            "product": product,
            "unit_amount": str(unit_amount),
            "currency": currency,
        }
        if recurring_interval:
            data["recurring[interval]"] = recurring_interval
        if nickname is not None:
            data["nickname"] = nickname
        if metadata:
            for k, v in metadata.items():
                data[f"metadata[{k}]"] = v
        return await self._request("POST", "/prices", data=data)

    # ========================================================================
    # Payment Intents
    # ========================================================================

    async def list_payment_intents(
        self,
        limit: int = 10,
        starting_after: str | None = None,
        customer: str | None = None,
    ) -> dict[str, Any]:
        """List payment intents."""
        return await self._request(
            "GET",
            "/payment_intents",
            params={"limit": limit, "starting_after": starting_after, "customer": customer},
        )

    # ========================================================================
    # Balance
    # ========================================================================

    async def get_balance(self) -> dict[str, Any]:
        """Retrieve account balance."""
        return await self._request("GET", "/balance")

    # ========================================================================
    # Payment Links
    # ========================================================================

    async def create_payment_link(
        self,
        price: str,
        quantity: int = 1,
        metadata: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Create a payment link."""
        data: dict[str, Any] = {
            "line_items[0][price]": price,
            "line_items[0][quantity]": str(quantity),
        }
        if metadata:
            for k, v in metadata.items():
                data[f"metadata[{k}]"] = v
        return await self._request("POST", "/payment_links", data=data)
