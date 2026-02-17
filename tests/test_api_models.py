"""Tests for Stripe API models."""

from mcp_stripe.api_models import (
    Balance,
    BalanceAmount,
    Customer,
    Invoice,
    PaymentIntent,
    PaymentLink,
    Price,
    PriceRecurring,
    Product,
    StripeList,
    Subscription,
)


def test_stripe_list() -> None:
    """Test StripeList model."""
    data = {
        "object": "list",
        "url": "/v1/customers",
        "has_more": True,
        "data": [{"id": "cus_1"}, {"id": "cus_2"}],
    }
    result = StripeList(**data)
    assert result.has_more is True
    assert len(result.data) == 2
    assert result.url == "/v1/customers"


def test_stripe_list_defaults() -> None:
    """Test StripeList defaults."""
    result = StripeList()
    assert result.has_more is False
    assert result.data == []


def test_customer_model() -> None:
    """Test Customer model parsing."""
    data = {
        "id": "cus_123",
        "object": "customer",
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1234567890",
        "description": "Test customer",
        "balance": 5000,
        "currency": "usd",
        "created": 1700000000,
        "delinquent": False,
        "livemode": False,
        "metadata": {"source": "api"},
        "tax_exempt": "none",
    }
    customer = Customer(**data)
    assert customer.id == "cus_123"
    assert customer.name == "Jane Doe"
    assert customer.email == "jane@example.com"
    assert customer.balance == 5000
    assert customer.metadata == {"source": "api"}


def test_customer_minimal() -> None:
    """Test Customer with only required fields."""
    customer = Customer(id="cus_456")
    assert customer.id == "cus_456"
    assert customer.name is None
    assert customer.email is None
    assert customer.balance == 0
    assert customer.metadata == {}


def test_invoice_model() -> None:
    """Test Invoice model parsing."""
    data = {
        "id": "in_123",
        "object": "invoice",
        "status": "open",
        "customer": "cus_123",
        "amount_due": 5000,
        "amount_paid": 0,
        "amount_remaining": 5000,
        "currency": "usd",
        "collection_method": "send_invoice",
        "created": 1700000000,
        "due_date": 1702592000,
    }
    invoice = Invoice(**data)
    assert invoice.id == "in_123"
    assert invoice.status == "open"
    assert invoice.amount_due == 5000
    assert invoice.customer == "cus_123"


def test_subscription_model() -> None:
    """Test Subscription model parsing."""
    data = {
        "id": "sub_123",
        "object": "subscription",
        "status": "active",
        "customer": "cus_123",
        "currency": "usd",
        "created": 1700000000,
        "current_period_start": 1700000000,
        "current_period_end": 1702592000,
        "cancel_at_period_end": False,
    }
    sub = Subscription(**data)
    assert sub.id == "sub_123"
    assert sub.status == "active"
    assert sub.cancel_at_period_end is False


def test_payment_intent_model() -> None:
    """Test PaymentIntent model parsing."""
    data = {
        "id": "pi_123",
        "object": "payment_intent",
        "status": "succeeded",
        "amount": 2000,
        "amount_received": 2000,
        "currency": "usd",
        "customer": "cus_123",
    }
    pi = PaymentIntent(**data)
    assert pi.id == "pi_123"
    assert pi.amount == 2000
    assert pi.status == "succeeded"


def test_balance_model() -> None:
    """Test Balance model parsing."""
    data = {
        "object": "balance",
        "available": [{"amount": 100000, "currency": "usd", "source_types": {"card": 100000}}],
        "pending": [{"amount": 5000, "currency": "usd", "source_types": {"card": 5000}}],
        "livemode": False,
    }
    balance = Balance(**data)
    assert len(balance.available) == 1
    assert balance.available[0].amount == 100000
    assert balance.available[0].currency == "usd"
    assert len(balance.pending) == 1


def test_balance_amount() -> None:
    """Test BalanceAmount model."""
    ba = BalanceAmount(amount=5000, currency="usd", source_types={"card": 5000})
    assert ba.amount == 5000
    assert ba.currency == "usd"


def test_product_model() -> None:
    """Test Product model parsing."""
    data = {
        "id": "prod_123",
        "object": "product",
        "name": "Premium Plan",
        "description": "Our premium offering",
        "active": True,
        "images": ["https://example.com/img.png"],
        "created": 1700000000,
        "updated": 1700000000,
    }
    product = Product(**data)
    assert product.id == "prod_123"
    assert product.name == "Premium Plan"
    assert product.active is True
    assert len(product.images) == 1


def test_price_model() -> None:
    """Test Price model parsing."""
    data = {
        "id": "price_123",
        "object": "price",
        "product": "prod_123",
        "type": "recurring",
        "active": True,
        "currency": "usd",
        "unit_amount": 1000,
        "recurring": {"interval": "month", "interval_count": 1, "usage_type": "licensed"},
    }
    price = Price(**data)
    assert price.id == "price_123"
    assert price.unit_amount == 1000
    assert price.type == "recurring"
    assert price.recurring is not None
    assert price.recurring.interval == "month"


def test_price_recurring() -> None:
    """Test PriceRecurring model."""
    recurring = PriceRecurring(interval="year", interval_count=1)
    assert recurring.interval == "year"
    assert recurring.usage_type == "licensed"


def test_price_one_time() -> None:
    """Test one-time Price without recurring."""
    price = Price(id="price_456", product="prod_123", currency="usd", unit_amount=500)
    assert price.recurring is None
    assert price.type == "one_time"


def test_payment_link_model() -> None:
    """Test PaymentLink model parsing."""
    data = {
        "id": "plink_123",
        "object": "payment_link",
        "active": True,
        "url": "https://buy.stripe.com/test_abc",
        "livemode": False,
    }
    link = PaymentLink(**data)
    assert link.id == "plink_123"
    assert link.url == "https://buy.stripe.com/test_abc"
    assert link.active is True
