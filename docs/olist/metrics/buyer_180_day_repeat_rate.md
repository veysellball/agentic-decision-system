### Buyer 180-Day Repeat Rate
- **Tier:** Diagnostic
- **Definition:** Proportion of first-time buyers who make a second purchase on a subsequent calendar day within 180 days, evaluated only on mature cohorts observed for at least 180 days.
- **Formula:** `(days_to_second <= 180).mean()` for customers where `first_date <= data_end - 180 days` (see `src/metrics.py → repeat_rate_within` & `first_two_purchases`)
- **Grain:** unique customer (`customer_unique_id`), cohort aggregated
- **Direction:** higher is better (contextualized by marketplace structural ceiling)
- **Owner:** Growth & Retention Marketing
- **Why it matters:** Provides reality-check on retention ceiling (1.99%), proving Olist's business model is fundamentally acquisition-driven.
- **Guardrail / counter-metric:** Cost of Acquisition vs Customer Lifetime Value.
- **Maturity:** requires 180 days of subsequent observation after the cohort acquisition window.
- **Caveats:** Same-day multi-item purchases are grouped as a single purchase day, eliminating false repeats from split basket dispatches.

---
