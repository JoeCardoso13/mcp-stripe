---
name: onboard-customer
description: >
  Creates a new Stripe customer, sets up a product and price if needed, and generates a
  payment link for their first purchase or subscription. Use when onboarding a new client,
  setting up a new customer with a payment plan, or creating a checkout link for someone.
license: MIT
compatibility: "Requires @nimblebraininc/stripe MCP server"
allowed-tools: "Read"
metadata:
  tags:
    - stripe
    - onboarding
    - customers
    - payments
  category: operations
  keywords:
    - onboard
    - customer
    - payment link
    - stripe
    - checkout
    - subscription
  version: "0.1.0"
  surfaces:
    - claude-code
  author:
    name: NimbleBrain Inc
  examples:
    - prompt: "Onboard jane@acme.com on the $99/month plan"
    - prompt: "Set up a new customer for our Premium product at $200/month"
    - prompt: "Create a payment link for a new client buying the Starter package"
---

# Onboard Customer

Create a new Stripe customer and generate a payment link for their first purchase.

## Workflow

1. **Check if the customer already exists**
   - If an email is provided, use `list_customers` with `email` filter
   - If the customer exists, ask the user whether to use the existing one or create new

2. **Create the customer**
   - Use `create_customer` with name, email, and any other details provided
   - Note the customer ID for reference

3. **Find or create a product**
   - Use `list_products` to check if the product already exists (match by name)
   - If not found, use `create_product` with the product name and description

4. **Find or create a price**
   - Use `list_prices` with the `product` filter to check for existing prices
   - Match on `unit_amount` and `recurring_interval` if applicable
   - If not found, use `create_price`:
     - Set `unit_amount` in cents (e.g. $99 = 9900)
     - Set `currency` (default "usd")
     - Set `recurring_interval` for subscriptions ("month", "year", etc.)
     - Omit `recurring_interval` for one-time purchases

5. **Create a payment link**
   - Use `create_payment_link` with the price ID
   - This generates a shareable URL the customer can use to pay

6. **Report results**

## Output Format

```
Customer onboarded!

Customer
--------
- ID:    {customer_id}
- Name:  {name}
- Email: {email}

Product & Price
---------------
- Product: {product_name}
- Price:   ${amount}/{interval} ({price_id})

Payment Link
-------------
{payment_link_url}

Share this link with the customer to complete their purchase.
```

## Important Notes

- Always check for existing customers by email before creating duplicates
- Always check for existing products/prices before creating duplicates
- Amounts are in **cents** (e.g. $99.00 = 9900)
- For subscriptions, set `recurring_interval` to "month" or "year"
- For one-time purchases, omit `recurring_interval`
- The payment link can be shared via email, chat, or embedded in a page
