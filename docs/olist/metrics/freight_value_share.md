### Freight Value Share
- **Tier:** Guardrail
- **Definition:** Proportion of total checkout merchandise plus shipping value that represents freight fees.
- **Formula:** `SUM(freight_value) / (SUM(item_value) + SUM(freight_value))` over valid purchases (see `src/metrics.py → ORDER_FACTS_SQL`)
- **Grain:** order / monetary value, aggregated by purchase month
- **Direction:** lower is better
- **Owner:** Logistics Commercial Partnerships
- **Why it matters:** High freight ratios disincentivize buyer checkout conversion and depress buyer willingness to purchase low-ticket items.
- **Guardrail / counter-metric:** Seller Net Margins and Carrier Service Quality.
- **Maturity:** final immediately at month close.
- **Caveats:** In multi-item baskets with multiple sellers, freight is accumulated across items.

---
