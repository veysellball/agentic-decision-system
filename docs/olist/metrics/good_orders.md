### Good Orders
- **Tier:** North Star
- **Definition:** Monthly count of delivered valid customer orders that arrived on or before the promised delivery date and received a positive customer review score of 4 or 5 stars.
- **Formula:** `COUNT(is_good_order)` where `is_good_order = is_on_time AND (review_score >= 4)` over valid purchases (`order_status NOT IN ('canceled', 'unavailable')`) (see `src/metrics.py → ORDER_FACTS_SQL` & `monthly_kpis`)
- **Grain:** order, aggregated by purchase month
- **Direction:** higher is better
- **Owner:** Executive Leadership / Marketplace Operations
- **Why it matters:** Aligns marketplace growth directly with fulfilled customer promises and customer delight, penalizing broken fulfillment promises and operational bottlenecks.
- **Guardrail / counter-metric:** Average promised delivery days (prevents inflating good orders by quoting excessively lax delivery windows) and Unit Economics / Freight Share.
- **Maturity:** final ~30–45 days after purchase month end (`MATURE_UNTIL = '2018-08-31'`) to ensure full carrier delivery and customer review submission windows settle.
- **Caveats:** Multiple reviews for an order are deduplicated using `arg_max(review_score, review_answer_timestamp)`; 8 delivered orders lack customer delivery dates and are excluded from `is_delivered`.

---
