"""Pydantic models for Stripe API responses."""

from typing import Any

from pydantic import BaseModel, Field

# ============================================================================
# Common Models
# ============================================================================


class StripeList(BaseModel):
    """Stripe list response wrapper."""

    object: str = Field(default="list", description="Always 'list'")
    url: str = Field(default="", description="URL for this list endpoint")
    has_more: bool = Field(default=False, description="Whether more results exist")
    data: list[dict[str, Any]] = Field(default_factory=list, description="List of objects")


class Address(BaseModel):
    """Stripe address object."""

    city: str | None = Field(None, description="City")
    country: str | None = Field(None, description="Two-letter country code")
    line1: str | None = Field(None, description="Address line 1")
    line2: str | None = Field(None, description="Address line 2")
    postal_code: str | None = Field(None, description="Postal code")
    state: str | None = Field(None, description="State or province")


# ============================================================================
# Customer
# ============================================================================


class Customer(BaseModel):
    """Stripe Customer object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="customer", description="Object type")
    name: str | None = Field(None, description="Full name or business name")
    email: str | None = Field(None, description="Email address")
    phone: str | None = Field(None, description="Phone number")
    description: str | None = Field(None, description="Description")
    address: Address | None = Field(None, description="Address")
    balance: int = Field(default=0, description="Balance in cents")
    currency: str | None = Field(None, description="Currency code")
    created: int = Field(default=0, description="Created timestamp")
    delinquent: bool = Field(default=False, description="Whether delinquent")
    default_source: str | None = Field(None, description="Default payment source ID")
    invoice_prefix: str | None = Field(None, description="Invoice prefix")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")
    tax_exempt: str | None = Field(None, description="Tax exempt status")


# ============================================================================
# Invoice
# ============================================================================


class Invoice(BaseModel):
    """Stripe Invoice object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="invoice", description="Object type")
    status: str | None = Field(None, description="Invoice status")
    customer: str | None = Field(None, description="Customer ID")
    customer_email: str | None = Field(None, description="Customer email")
    customer_name: str | None = Field(None, description="Customer name")
    amount_due: int = Field(default=0, description="Amount due in cents")
    amount_paid: int = Field(default=0, description="Amount paid in cents")
    amount_remaining: int = Field(default=0, description="Amount remaining in cents")
    subtotal: int = Field(default=0, description="Subtotal in cents")
    total: int = Field(default=0, description="Total in cents")
    currency: str | None = Field(None, description="Currency code")
    collection_method: str | None = Field(None, description="Collection method")
    created: int = Field(default=0, description="Created timestamp")
    due_date: int | None = Field(None, description="Due date timestamp")
    hosted_invoice_url: str | None = Field(None, description="Hosted invoice URL")
    invoice_pdf: str | None = Field(None, description="Invoice PDF URL")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")


# ============================================================================
# Subscription
# ============================================================================


class Subscription(BaseModel):
    """Stripe Subscription object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="subscription", description="Object type")
    status: str = Field(default="", description="Subscription status")
    customer: str = Field(default="", description="Customer ID")
    currency: str | None = Field(None, description="Currency code")
    created: int = Field(default=0, description="Created timestamp")
    current_period_start: int | None = Field(None, description="Current period start")
    current_period_end: int | None = Field(None, description="Current period end")
    cancel_at_period_end: bool = Field(default=False, description="Cancel at period end")
    canceled_at: int | None = Field(None, description="Canceled timestamp")
    ended_at: int | None = Field(None, description="Ended timestamp")
    trial_start: int | None = Field(None, description="Trial start timestamp")
    trial_end: int | None = Field(None, description="Trial end timestamp")
    default_payment_method: str | None = Field(None, description="Default payment method ID")
    latest_invoice: str | None = Field(None, description="Latest invoice ID")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")


# ============================================================================
# PaymentIntent
# ============================================================================


class PaymentIntent(BaseModel):
    """Stripe PaymentIntent object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="payment_intent", description="Object type")
    status: str = Field(default="", description="Payment intent status")
    amount: int = Field(default=0, description="Amount in cents")
    amount_received: int = Field(default=0, description="Amount received")
    currency: str = Field(default="", description="Currency code")
    customer: str | None = Field(None, description="Customer ID")
    description: str | None = Field(None, description="Description")
    payment_method: str | None = Field(None, description="Payment method ID")
    created: int = Field(default=0, description="Created timestamp")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")


# ============================================================================
# Balance
# ============================================================================


class BalanceAmount(BaseModel):
    """Balance amount for a specific currency."""

    amount: int = Field(default=0, description="Amount in cents")
    currency: str = Field(default="", description="Currency code")
    source_types: dict[str, int] = Field(default_factory=dict, description="Amount by source type")


class Balance(BaseModel):
    """Stripe Balance object."""

    object: str = Field(default="balance", description="Object type")
    available: list[BalanceAmount] = Field(default_factory=list, description="Available balance")
    pending: list[BalanceAmount] = Field(default_factory=list, description="Pending balance")
    livemode: bool = Field(default=False, description="Live mode flag")


# ============================================================================
# Product
# ============================================================================


class Product(BaseModel):
    """Stripe Product object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="product", description="Object type")
    name: str = Field(default="", description="Product name")
    description: str | None = Field(None, description="Description")
    active: bool = Field(default=True, description="Whether active")
    default_price: str | None = Field(None, description="Default price ID")
    images: list[str] = Field(default_factory=list, description="Image URLs")
    created: int = Field(default=0, description="Created timestamp")
    updated: int = Field(default=0, description="Updated timestamp")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")


# ============================================================================
# Price
# ============================================================================


class PriceRecurring(BaseModel):
    """Price recurring configuration."""

    interval: str = Field(default="", description="Billing interval (day/week/month/year)")
    interval_count: int = Field(default=1, description="Intervals between billings")
    usage_type: str = Field(default="licensed", description="Usage type")


class Price(BaseModel):
    """Stripe Price object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="price", description="Object type")
    product: str = Field(default="", description="Product ID")
    type: str = Field(default="one_time", description="Price type (one_time/recurring)")
    active: bool = Field(default=True, description="Whether active")
    currency: str = Field(default="", description="Currency code")
    unit_amount: int | None = Field(None, description="Amount in cents")
    billing_scheme: str = Field(default="per_unit", description="Billing scheme")
    recurring: PriceRecurring | None = Field(None, description="Recurring config")
    nickname: str | None = Field(None, description="Nickname")
    lookup_key: str | None = Field(None, description="Lookup key")
    created: int = Field(default=0, description="Created timestamp")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")


# ============================================================================
# Payment Link
# ============================================================================


class PaymentLink(BaseModel):
    """Stripe Payment Link object."""

    id: str = Field(..., description="Unique identifier")
    object: str = Field(default="payment_link", description="Object type")
    active: bool = Field(default=True, description="Whether active")
    url: str = Field(default="", description="Payment link URL")
    livemode: bool = Field(default=False, description="Live mode flag")
    metadata: dict[str, str] = Field(default_factory=dict, description="Metadata")
