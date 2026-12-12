### Good Review Rate
- **Tier:** Input metric (Customer Experience & Quality)
- **Definition:** Share of on-time delivered orders that receive a customer satisfaction rating of 4 or 5 stars.
- **Formula:** `good_orders / on_time` where `good_orders = (is_on_time AND review_score >= 4)` (see `src/metrics.py → monthly_kpis`)
- **Grain:** order, aggregated by purchase month
- **Direction:** higher is better
- **Owner:** Seller Quality & Customer Support
- **Why it matters:** Captures item accuracy, product quality, seller communication, and packaging condition conditional on punctuality.
- **Guardrail / counter-metric:** Review response rate (`no_review` share) — selective review drops could bias ratings upward.
- **Maturity:** final ~30–45 days after month end as customers submit reviews post-delivery.
- **Caveats:** 11.6% of orders received review surveys but ~0.6% have missing reviews; where multiple review surveys were completed for a single order, the latest review by answer timestamp is retained.

---
