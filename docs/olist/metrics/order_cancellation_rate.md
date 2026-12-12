### Order Cancellation Rate
- **Tier:** Guardrail
- **Definition:** Share of all placed order attempts that end in cancellation or product unavailability.
- **Formula:** `COUNT(order_status IN ('canceled', 'unavailable')) / COUNT(*)` over all orders (see `src/metrics.py → ORDER_FACTS_SQL`)
- **Grain:** order, aggregated by purchase month
- **Direction:** lower is better
- **Owner:** Merchant Reliability & Payment / Fraud Systems
- **Why it matters:** High cancellations flag merchant stockouts, payment processing friction, or seller abandonment before fulfillment starts.
- **Guardrail / counter-metric:** Valid Orders Placed.
- **Maturity:** final ~15–30 days after month end as pending/failed fulfillment orders resolve to canceled.
- **Caveats:** Some cancellations occur after payment authorization; others occur due to seller inventory stockouts.

---
