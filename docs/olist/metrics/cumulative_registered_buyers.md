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
