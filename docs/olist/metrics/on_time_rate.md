### On-Time Rate
- **Tier:** Input metric (Fulfilment)
- **Definition:** Share of delivered orders that arrived on or before the estimated promised delivery date.
- **Formula:** `on_time / delivered` — day-level comparison where `is_on_time = (is_delivered AND CAST(order_delivered_customer_date AS DATE) <= CAST(order_estimated_delivery_date AS DATE))` (see `src/metrics.py → ORDER_FACTS_SQL` & `monthly_kpis`)
- **Grain:** order, aggregated by purchase month
- **Direction:** higher is better
- **Owner:** Logistics & Fulfillment Routing
- **Why it matters:** The single largest driver of review score and customer satisfaction in Olist (4.29★ on time vs 2.27★ late).
- **Guardrail / counter-metric:** Average promised delivery days — padding promised delivery windows artificially boosts on-time rate while harming buyer conversion.
- **Maturity:** final ~30–45 days after month end (see `src/metrics.py → MATURE_UNTIL`).
- **Caveats:** 1 order was delivered without a recorded carrier pickup timestamp (`order_delivered_carrier_date IS NULL`). Comparison is computed at the calendar day grain because estimated delivery dates are dates without time components.

---
