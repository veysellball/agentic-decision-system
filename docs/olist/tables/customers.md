# customers

**Grain:** one row per order-level customer record (`customer_id` is generated fresh for every order).
**Keys:** `customer_id` (PK).

| Column | Type | Meaning |
|---|---|---|
| `customer_id` | VARCHAR | Per-order customer key (joins to `orders.customer_id`) |
| `customer_unique_id` | VARCHAR | Persistent person/account identifier across multiple orders |
| `customer_zip_code_prefix` | VARCHAR | First 5 digits of customer zip code |
| `customer_city` | VARCHAR | Customer city name |
| `customer_state` | VARCHAR | 2-letter Brazilian state code (e.g., `SP`, `RJ`, `MG`) |

**Gotchas**
- `customer_id` is **per order**, NOT per person. To count unique customers or compute repeat-purchase rate, always use `customer_unique_id`.
