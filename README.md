# @nimblebraininc/stripe

MCP server for the [Stripe API](https://docs.stripe.com/api). Manage customers, invoices, subscriptions, products, prices, payments, and more.

## Tools

| Tool | Description |
|------|-------------|
| `list_customers` | List customers with optional email filter |
| `get_customer` | Retrieve a customer by ID |
| `create_customer` | Create a new customer |
| `list_invoices` | List invoices with optional filters |
| `create_invoice` | Create a draft invoice for a customer |
| `send_invoice` | Finalize and send an invoice |
| `list_subscriptions` | List subscriptions with optional filters |
| `list_products` | List products |
| `create_product` | Create a new product |
| `list_prices` | List prices with optional product filter |
| `create_price` | Create a new price for a product |
| `list_payment_intents` | List payment intents |
| `get_balance` | Retrieve account balance |
| `create_payment_link` | Create a shareable payment link |

## Setup

1. Get your API key from [Stripe Dashboard](https://dashboard.stripe.com/apikeys)
2. Configure via mpak:
   ```bash
   mpak config set @nimblebraininc/stripe api_key sk_test_...
   ```

## Development

```bash
uv sync --dev
uv run pytest tests/ -v
make check
```

## License

MIT
