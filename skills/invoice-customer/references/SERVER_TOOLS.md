# Stripe MCP Server Tools

## Customer Tools
- `list_customers(limit, starting_after, email)` - List customers, optionally filter by email
- `get_customer(customer_id)` - Retrieve a customer by ID
- `create_customer(name, email, phone, description)` - Create a new customer

## Invoice Tools
- `list_invoices(limit, starting_after, customer, status)` - List invoices with filters
- `create_invoice(customer, collection_method, days_until_due, description)` - Create a draft invoice
- `send_invoice(invoice_id)` - Finalize and send an invoice

## Subscription Tools
- `list_subscriptions(limit, starting_after, customer, status)` - List subscriptions

## Product & Price Tools
- `list_products(limit, starting_after, active)` - List products
- `create_product(name, description, active)` - Create a product
- `list_prices(limit, starting_after, product, active)` - List prices
- `create_price(product, unit_amount, currency, recurring_interval, nickname)` - Create a price

## Payment Tools
- `list_payment_intents(limit, starting_after, customer)` - List payment intents
- `get_balance()` - Get account balance (available + pending)
- `create_payment_link(price, quantity)` - Create a shareable payment link
