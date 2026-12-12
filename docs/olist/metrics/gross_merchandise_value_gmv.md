### Gross Merchandise Value (GMV)
- **Tier:** Rejected (Vanity / Lagging Financial Outcome)
- **Definition:** Total monetary value of items sold across valid orders.
- **Formula:** `SUM(item_value)` where `is_valid_purchase` (see `src/metrics.py → monthly_kpis`)
- **Grain:** monetary currency (BRL), aggregated by purchase month
- **Direction:** higher is better
- **Owner:** Commercial / Finance
- **Why it was rejected as North Star:** GMV is completely blind to service quality and operational breakdowns. During Black Friday (Nov 2017), GMV peaked at 1.00M BRL (+52% MoM) while on-time delivery collapsed to 87.6% and over 2,200 buyers experienced severe fulfillment failures. Steering by GMV rewards shipping late orders and masks customer churn.
- **Guardrail / counter-metric:** Good Orders, On-Time Rate.
- **Maturity:** final immediately at month close.
- **Caveats:** Excludes shipping charges; subject to ticket price skew from rare high-value transactions.

---
