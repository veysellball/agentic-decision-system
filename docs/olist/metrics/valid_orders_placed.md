### Valid Orders Placed
- **Tier:** Input metric (Demand & Acquisition)
- **Definition:** Total count of orders placed in the purchase month excluding canceled or unavailable orders.
- **Formula:** `COUNT(order_id)` where `order_status NOT IN ('canceled', 'unavailable')` (see `src/metrics.py → monthly_kpis`)
- **Grain:** order, aggregated by purchase month
- **Direction:** higher is better
- **Owner:** Marketing & Category Acquisition
- **Why it matters:** Direct volume driver representing marketplace scale and buyer top-of-funnel acquisition throughput.
- **Guardrail / counter-metric:** Order cancellation rate and Average order freight share.
- **Maturity:** final immediately at month close (orders placed within month are fixed; status updates settle within ~7 days).
- **Caveats:** Multi-seller cart checkouts produce multiple distinct `order_id` records in Olist, which are tracked as distinct orders at the order level.

---
