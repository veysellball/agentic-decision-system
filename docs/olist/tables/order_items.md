# order_items

**Grain:** one row per item in an order (an order with 3 items has 3 rows).
**Keys:** `(order_id, order_item_id)` (PK). Joins: `order_id` → `orders`, `product_id` → `products`, `seller_id` → `sellers`.

| Column | Type | Meaning |
|---|---|---|
| `order_id` | VARCHAR | Order identifier |
| `order_item_id` | INTEGER | 1, 2, 3 … position of the item within the order |
| `product_id` | VARCHAR | Product identifier |
| `seller_id` | VARCHAR | Seller identifier |
| `shipping_limit_date` | TIMESTAMP | Seller's deadline to hand over the item to the carrier |
| `price` | DOUBLE | Item price in BRL, **excluding** freight |
| `freight_value` | DOUBLE | Freight cost for this item, in BRL |

**Gotchas**
- Joining `orders` → `order_items` multiplies order-level columns. Never `COUNT(*)` orders after this join — use `COUNT(DISTINCT order_id)`.
- Item value (GMV) comes from `price` here, **NOT** from `order_payments.payment_value` (which includes freight and can be split across several payment rows).
