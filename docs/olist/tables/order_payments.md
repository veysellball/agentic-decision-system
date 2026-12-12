# order_payments

**Grain:** one row per payment method/installment record for an order (an order can have multiple rows, e.g., voucher + credit card).
**Keys:** `(order_id, payment_sequential)` (PK). Joins: `order_id` → `orders`.

| Column | Type | Meaning |
|---|---|---|
| `order_id` | VARCHAR | Order identifier |
| `payment_sequential` | INTEGER | Sequence number of the payment method used for the order (1, 2, …) |
| `payment_type` | VARCHAR | Payment method (`credit_card`, `boleto`, `voucher`, `debit_card`, `not_defined`) |
| `payment_installments` | INTEGER | Number of installments chosen |
| `payment_value` | DOUBLE | Total amount paid in this payment row (BRL), **including** freight |

**Gotchas**
- Several rows can exist per order (e.g., partial voucher + credit card). Joining directly to `orders` or `order_items` will fan out rows and double-count `price` or order counts.
- `payment_value` includes freight; do **not** use it for item-level GMV (use `order_items.price` instead).
