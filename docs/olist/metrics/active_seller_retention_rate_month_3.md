### Active Seller Retention Rate (Month 3)
- **Tier:** Diagnostic
- **Definition:** Percentage of sellers in an acquisition cohort who record at least one sale 3 months after their initial sale month.
- **Formula:** `counts[3] / counts[0]` from cohort matrix of distinct active `seller_id` per month (see `src/metrics.py → cohort_matrix`)
- **Grain:** seller (`seller_id`), cohort aggregated
- **Direction:** higher is better
- **Owner:** Seller Onboarding & Merchant Success
- **Why it matters:** Verifies supply-side liquidity and merchant health; while buyer retention is 0.24% at month 3, seller retention is 49.19%, proving supply retention is the true marketplace flywheel.
- **Guardrail / counter-metric:** Seller churn rate and catalog active SKU diversity.
- **Maturity:** requires 90 days of observation following the seller's initial active sale month.
- **Caveats:** Measures presence of at least 1 valid sale in the calendar month; does not measure item catalog size.

---
