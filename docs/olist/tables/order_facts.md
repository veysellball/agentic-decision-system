# order_facts

One row per `order_id` — pre-joined semantic layer table combining `orders`, `customers`, `order_items`, `order_payments`, and `order_reviews` without join fanout.

## Columns
- `order_id` (VARCHAR): Primary key.
- `customer_id` (VARCHAR): Foreign key to `customers`.
- `customer_state` (VARCHAR): 2-letter Brazilian state code of the customer.
- `order_status` (VARCHAR): Order status (`delivered`, `canceled`, `unavailable`, etc.).
- `order_purchase_timestamp` (TIMESTAMP): When the order was placed.
- `is_valid_purchase` (BOOLEAN): `TRUE` when `order_status NOT IN ('canceled', 'unavailable')`.
- `is_delivered` (BOOLEAN): `TRUE` when `order_status = 'delivered'` and `order_delivered_customer_date IS NOT NULL`.
- `is_on_time` (BOOLEAN): `TRUE` when `is_delivered` is `TRUE` and `CAST(order_delivered_customer_date AS DATE) <= CAST(order_estimated_delivery_date AS DATE)`.
- `item_value` (DOUBLE): Sum of `price` across all items in the order (GMV).
- `freight_value` (DOUBLE): Sum of `freight_value` across all items in the order.
- `item_count` (BIGINT): Number of items in the order.
- `total_payment` (DOUBLE): Sum of `payment_value` for the order.
- `review_score` (DOUBLE): Average `review_score` for the order (1–5, NULL if no review).

## When to use
Prefer `order_facts` for order-level metrics (`GMV`, `on_time_rate`, `delivered_rate`, `freight_value_share`, `good_review_rate`) and state-level aggregations to avoid join fanout.
