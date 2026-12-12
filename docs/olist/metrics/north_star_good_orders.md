## North Star:Good Orders (On-Time + 4–5★ Rating)

**Definition:** The monthly count of delivered customer orders that arrived on or before the promised delivery date and received a review score of 4 or 5 stars.
**Why this one:** "Good Orders" wins because it couples marketplace throughput directly with fulfilled customer promise, scoring highest across value capture, actionability, and gaming resistance (Scorecard Total: 16/18). Unlike raw GMV or delivered orders, it penalizes delivery bottlenecks and poor service quality, reflecting true sustainable marketplace health.

### Why not retention?
- Only **1.99%** of customers buy again within 180 days (censoring-aware cohort calculation, Q2).
- **10.32%** of "repeat purchases" happen within 7 days — reflecting split multi-item shipments, immediate forgotten add-ons, or replacement orders rather than genuine brand loyalty (Q3).
- Doubling the buyer repeat rate (an extreme doubling of repeat customers) would add only **≈ 2.17%** to GMV; meanwhile, new customer acquisition expanded order volume by **+50.3%** year over year (August 2017 to August 2018, Q5).
- The relationship that does recur is with **sellers**: **49.19%** of sellers remain active 3 months after their first sale vs only **0.24%** of buyers (Q6). → Seller retention is therefore tracked as an **Input / Health Diagnostic metric**, not a buyer North Star.

### Why not GMV?
GMV is a lagging financial outcome that is blind to service quality and operational breakdown. In November 2017 (Black Friday), GMV surged to a record 1.00M BRL (+52% MoM) and orders spiked to 7,423, yet on-time delivery collapsed to 87.6% (vs 95.8% in October) and 2,284 customers received poor experiences, creating massive downstream customer friction and review degradation.

### How it could be gamed, and the guardrail
- **Gaming Risk:** Logistics or sellers could artificially inflate "good orders" and on-time performance by padding estimated delivery windows (promising 45+ days so deliveries are technically never late), which harms customer conversion.
- **Guardrail Metric:** **Average Promised Delivery Days** (tracked monthly alongside On-Time Rate) and **Cancellation Rate**.

### How it decomposes
$$\text{good\_orders} = \text{orders} \times \text{delivered\_rate} \times \text{on\_time\_rate} \times \text{good\_review\_rate}$$
Taking logarithms turns this into an exact additive decomposition for month-over-month shifts ($\Delta \ln \text{good\_orders}$):
- **Orders:** Owned by Marketing & Category Acquisition.
- **Delivered Rate:** Owned by Carrier Operations & Checkout Fraud/Approval.
- **On-Time Rate:** Owned by Logistics & Fulfillment Routing.
- **Good Review Rate:** Owned by Seller Quality & Customer Support.

### What changed my mind
Prior (Step 3.4): Monthly GMV / Delivered Orders (expected standard e-commerce volume and revenue steering).
Final: **Good Orders (On-time + 4–5★)**.
Evidence that moved me: The stark divergence during Black Friday (November 2017) demonstrated that GMV rewards shipping delays and inventory stockouts that degrade buyer trust. Furthermore, proving that buyer repeat purchase rate is capped below 2% confirmed that Olist cannot be steered by retention loops, but must maximize customer satisfaction on each first-time acquisition funnel.

---

## 📚 Metric Dictionary

> **Source of Truth Rule:** Every metric definition and formula below adheres strictly to the canonical implementations in `src/metrics.py`. Delivery and quality metrics are reported only for mature months up to `2018-08-31` (`MATURE_UNTIL`).

---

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

### Delivered Rate
- **Tier:** Input metric (Carrier Operations & Reliability)
- **Definition:** Proportion of placed valid orders that reach final delivered status to the customer.
- **Formula:** `delivered / orders` where `delivered = (order_status == 'delivered' AND order_delivered_customer_date IS NOT NULL)` (see `src/metrics.py → monthly_kpis`)
- **Grain:** order, aggregated by purchase month
- **Direction:** higher is better
- **Owner:** Carrier Operations & Checkout Fraud/Approval
- **Why it matters:** Measures fulfillment leakage and lost orders between checkout confirmation and final physical handover.
- **Guardrail / counter-metric:** Carrier transit lead time and order cancellation rate.
- **Maturity:** final ~30 days after month end; late in-transit orders settle over 2–4 weeks.
- **Caveats:** 8 orders marked as 'delivered' in Olist have `NULL` customer delivery timestamps and are not counted as delivered.

---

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

### Cumulative Registered Buyers
- **Tier:** Rejected (Cumulative Vanity Metric)
- **Definition:** Cumulative running total of unique customer accounts created or seen over time.
- **Formula:** Cumulative distinct count of `customer_unique_id`.
- **Grain:** count over all-time history
- **Direction:** higher is better (monotonically non-decreasing)
- **Owner:** Growth Marketing
- **Why it was rejected as North Star:** Strictly monotonic metric that can never go down, even when the platform is deteriorating, failing to fulfill orders, or hemorrhaging active buyers. Conceals inactive users and dead customer accounts.
- **Guardrail / counter-metric:** Monthly Active Buyers, Good Orders.
- **Maturity:** instantaneous.
- **Caveats:** Flawed e-commerce proxy that measures past traffic rather than present operational health.

---

### Raw Review Score Average
- **Tier:** Rejected (Unconditioned Average)
- **Definition:** Unweighted arithmetic mean of customer review scores across all delivered or received orders.
- **Formula:** `AVG(review_score)` across all reviewed orders.
- **Grain:** order review, aggregated by month
- **Direction:** higher is better
- **Owner:** Customer Experience
- **Why it was rejected as North Star:** Arithmetic averages hide multimodal distributions (bimodal 1-star vs 5-star polarization). An average of 4.1★ can easily mask a doubling of catastrophic 1-star reviews if 5-star volume grows. "Good Orders" cleanly thresholds at 4–5★ while conditioning explicitly on on-time delivery.
- **Guardrail / counter-metric:** % 1-star reviews, On-time rate.
- **Maturity:** final ~30 days post month end.
- **Caveats:** Heavily biased by delivery punctuality (4.29★ on-time vs 2.27★ late).
