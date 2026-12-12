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
