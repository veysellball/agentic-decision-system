### Average Promised Delivery Days
- **Tier:** Guardrail
- **Definition:** Mean calendar days between order purchase date and estimated promised delivery date.
- **Formula:** `AVG(DATE_DIFF('day', CAST(order_purchase_timestamp AS DATE), CAST(order_estimated_delivery_date AS DATE)))` over valid orders (see `src/metrics.py → ORDER_FACTS_SQL` & `monthly_kpis`)
- **Grain:** order, aggregated by purchase month
- **Direction:** neutral / lower is better (subject to maintaining high on-time delivery)
- **Owner:** Logistics Planning & Promise Engine
- **Why it matters:** Prevents operations from gaming the On-Time Rate by quoting excessively padded delivery estimates that depress conversion.
- **Guardrail / counter-metric:** On-Time Rate (compressing promised days must not cause delivery failures).
- **Maturity:** final immediately at month close (both purchase date and estimated date are established at checkout).
- **Caveats:** Extreme outliers exist due to cross-country transit to remote states (e.g., Acre, Roraima); evaluated using both mean and median.

---
