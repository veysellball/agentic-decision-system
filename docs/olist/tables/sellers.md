# sellers

**Grain:** one row per seller.
**Keys:** `seller_id` (PK).

| Column | Type | Meaning |
|---|---|---|
| `seller_id` | VARCHAR | Unique seller identifier (joins to `order_items.seller_id`) |
| `seller_zip_code_prefix` | VARCHAR | First 5 digits of seller zip code |
| `seller_city` | VARCHAR | Seller city name |
| `seller_state` | VARCHAR | 2-letter Brazilian state code (e.g., `SP`, `RJ`, `MG`) |

**Gotchas**
- A single order can contain items from multiple different sellers (`order_items`).
