# orders

**Grain:** one row per customer order.
**Keys:** `order_id` (PK). Joins: `customer_id` → `customers`.

| Column | Type | Meaning |
|---|---|---|
| `order_id` | VARCHAR | Unique order identifier |
| `customer_id` | VARCHAR | Order-level customer key (unique per order, not per person) |
| `order_status` | VARCHAR | Status (`delivered`, `shipped`, `canceled`, `invoiced`, `processing`, `unavailable`, `created`, `approved`) |
| `order_purchase_timestamp` | TIMESTAMP | When the customer placed the order |
| `order_approved_at` | TIMESTAMP | When payment was approved |
| `order_delivered_carrier_date` | TIMESTAMP | When the order was handed over to the carrier |
| `order_delivered_customer_date` | TIMESTAMP | When the customer received the order |
| `order_estimated_delivery_date` | TIMESTAMP | Promised delivery date shown at checkout |

**Gotchas**
- On-time delivery is a **date-level** comparison (`CAST(order_delivered_customer_date AS DATE) <= CAST(order_estimated_delivery_date AS DATE)`), not timestamp-level.
- Only `order_status = 'delivered'` orders count for delivery/on-time metrics.
- 8 `delivered` orders have `NULL` in `order_delivered_customer_date` — exclude or handle them explicitly.
- Reliable data coverage is **2017-01 to 2018-08**; earlier and later months are sparse.
- Joining `orders` → `order_items` or `orders` → `order_payments` multiplies order-level rows. Never `COUNT(*)` orders after those joins — use `COUNT(DISTINCT order_id)`.
