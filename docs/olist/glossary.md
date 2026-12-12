# Olist Business Glossary

## GMV vs Payment Value
- **GMV (Gross Merchandise Value)** is the sum of `order_items.price` (item price in BRL, excluding freight).
- **Payment Value** (`order_payments.payment_value`) is the total amount paid by the customer, which **includes freight** and can be split across multiple payment rows (e.g., credit card + voucher, or installments).
- Always compute GMV from `order_items.price`, never from `order_payments.payment_value`.

## Valid Order
- A **valid order** excludes `canceled` and `unavailable` orders (`order_status NOT IN ('canceled', 'unavailable')`).
- For delivery and satisfaction metrics (e.g., On-Time Rate, Good Orders), only `delivered` orders (`order_status = 'delivered'`) with a non-null `order_delivered_customer_date` are included (8 delivered orders in the dataset have no delivery date).

## Buyer
- In `orders` and `customers`, `customer_id` is **per-order**, not per-person.
- The actual person/buyer is `customers.customer_unique_id`. Always join `orders` to `customers` on `customer_id` and count `DISTINCT customer_unique_id` when measuring unique buyers or repeat purchase rates.

## Late Delivery
- An order is **late** if `DATE(order_delivered_customer_date) > DATE(order_estimated_delivery_date)` (date-level comparison, not timestamp).
- Conversely, an order is **on-time** if `DATE(order_delivered_customer_date) <= DATE(order_estimated_delivery_date)`.

## Black Friday Spike
- In **November 2017** (Black Friday), order volume spiked to 7,423 orders and GMV reached 1.00M BRL (+52% MoM), but logistics capacity was overwhelmed: on-time delivery dropped from 95.8% (October 2017) to 87.6% (November 2017).

## Data Window
- Reliable data coverage is **2017-01 through 2018-08** (inclusive).
- Months before 2017-01 and after 2018-08 are sparse/incomplete and should be excluded from trend comparisons unless explicitly requested.

## Not in the Data
The Olist dataset does **not** contain:
- Product costs, COGS, or profit / margin
- Marketing spend, ad channels, or CAC
- Customer demographics (age, gender, income)
- Website traffic, sessions, page views, or conversion funnel events

If a user asks about any of these, state clearly that the data is not available in the database.

## Internal / Tool-Only Tables
- `causal_base` and `geolocation` are used by the causal tool; don't query them for business questions.
