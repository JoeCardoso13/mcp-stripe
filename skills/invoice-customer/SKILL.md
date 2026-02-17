---
name: invoice-customer
description: >
  Looks up a Stripe customer by email or name, creates a draft invoice, and sends it.
  Use when the user wants to invoice a customer, bill a client, or send a payment request.
license: MIT
compatibility: "Requires @nimblebraininc/stripe MCP server"
allowed-tools: "Read"
metadata:
  tags:
    - stripe
    - invoicing
    - billing
  category: operations
  keywords:
    - invoice
    - billing
    - stripe
    - payment
    - customer
  version: "0.1.0"
  surfaces:
    - claude-code
  author:
    name: NimbleBrain Inc
  examples:
    - prompt: "Invoice jane@acme.com for $500 for consulting"
    - prompt: "Send a $2000 invoice to customer cus_abc123"
    - prompt: "Bill Acme Corp $150 for the January retainer"
---

# Invoice Customer

Create and send a Stripe invoice to a customer.

## Workflow

1. **Find the customer**
   - If given an email, use `list_customers` with the `email` filter
   - If given a customer ID (starts with `cus_`), use `get_customer` directly
   - If given a name, use `list_customers` and search the results
   - If no customer is found, ask the user if they want to create one with `create_customer`

2. **Create the invoice**
   - Use `create_invoice` with the customer ID
   - Set `collection_method` to `"send_invoice"` (default)
   - Set `days_until_due` to 30 unless the user specifies otherwise
   - Include a `description` summarizing what the invoice is for

3. **Send the invoice**
   - Use `send_invoice` with the invoice ID to finalize and send it
   - Report the invoice ID and hosted URL back to the user

## Output Format

After sending, report:
```
Invoice sent!
- Invoice: {invoice_id}
- Customer: {customer_name} ({customer_email})
- Amount: ${amount}
- Due: {due_date}
- Link: {hosted_invoice_url}
```

## Important Notes

- Invoices are created in **draft** status, then finalized and sent in one step via `send_invoice`
- The `send_invoice` tool handles both finalization and sending
- Amounts in Stripe are in **cents** (e.g. $50.00 = 5000)
- If the user doesn't specify a due date, default to 30 days
