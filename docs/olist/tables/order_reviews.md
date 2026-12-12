# order_reviews

**Grain:** one row per customer review (an order can occasionally have multiple reviews).
**Keys:** `review_id` (not strictly unique across orders; `(review_id, order_id)`). Joins: `order_id` → `orders`.

| Column | Type | Meaning |
|---|---|---|
| `review_id` | VARCHAR | Review identifier |
| `order_id` | VARCHAR | Order identifier |
| `review_score` | INTEGER | Customer rating from 1 (worst) to 5 (best) |
| `review_comment_title` | VARCHAR | Optional short title of the review (Portuguese) |
| `review_comment_message` | VARCHAR | Optional review body text (Portuguese) |
| `review_creation_date` | TIMESTAMP | When the satisfaction survey was sent |
| `review_answer_timestamp` | TIMESTAMP | When the customer submitted the review |

**Gotchas**
- Some orders have several reviews — **deduplicate** before joining to `orders` (keep the latest `review_answer_timestamp` per `order_id`, e.g., using `ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY review_answer_timestamp DESC)`).
- Many reviews have `NULL` comment titles and messages; `review_score` is always present.
