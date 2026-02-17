---
name: subscription-report
description: >
  Generates a summary report of active Stripe subscriptions including MRR, customer count,
  and account balance. Use when the user wants a revenue overview, subscription metrics,
  or a business health snapshot.
license: MIT
compatibility: "Requires @nimblebraininc/stripe MCP server"
allowed-tools: "Read"
metadata:
  tags:
    - stripe
    - subscriptions
    - revenue
    - reporting
  category: operations
  keywords:
    - subscriptions
    - MRR
    - revenue
    - report
    - stripe
    - metrics
  version: "0.1.0"
  surfaces:
    - claude-code
  author:
    name: NimbleBrain Inc
  examples:
    - prompt: "Show me a subscription report"
    - prompt: "What's our MRR?"
    - prompt: "How many active subscribers do we have?"
---

# Subscription Report

Generate a snapshot of Stripe subscription metrics and account balance.

## Workflow

1. **Fetch active subscriptions**
   - Use `list_subscriptions` with `status="active"` and `limit=100`
   - If `has_more` is true, paginate using `starting_after` with the last subscription ID
   - Continue until all active subscriptions are collected

2. **Fetch account balance**
   - Use `get_balance` to get available and pending amounts

3. **Resolve customer names** (for the top subscribers table)
   - For each unique customer ID in the subscriptions, use `get_customer` to get their name/email
   - Limit to the top 10 customers by subscription value to avoid excessive API calls

4. **Calculate metrics**
   - **Total active subscriptions**: count of active subscriptions
   - **MRR (Monthly Recurring Revenue)**: sum up each subscription's monthly value
     - For subscriptions with `interval=month`: use the price amount directly
     - For `interval=year`: divide by 12
     - For `interval=week`: multiply by 4.33
     - For `interval=day`: multiply by 30
   - **Unique customers**: count of distinct customer IDs
   - **Available balance**: from `get_balance`
   - **Pending balance**: from `get_balance`

## Output Format

```
Stripe Subscription Report
==========================

Summary
-------
Active subscriptions: {count}
Unique customers:     {count}
MRR:                  ${mrr}
Available balance:    ${available}
Pending balance:      ${pending}

Top Subscribers
---------------
| Customer            | Plan          | Amount/mo |
|---------------------|---------------|-----------|
| {name}              | {plan_name}   | ${amount} |
| ...                 | ...           | ...       |

Status Breakdown
----------------
- Active:    {count}
- Trialing:  {count}
- Past due:  {count}
- Canceled:  {count}
```

## Important Notes

- Amounts in Stripe are in **cents** -- divide by 100 for display
- Paginate through all results if `has_more` is true
- For the status breakdown, make separate `list_subscriptions` calls with different `status` filters
- Keep the report concise -- show top 10 subscribers at most
