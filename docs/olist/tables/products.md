# products

**Grain:** one row per unique product.
**Keys:** `product_id` (PK). Joins: `product_category_name` → `category_translation`.

| Column | Type | Meaning |
|---|---|---|
| `product_id` | VARCHAR | Unique product identifier |
| `product_category_name` | VARCHAR | Category name in **Portuguese** |
| `product_name_lenght` | INTEGER | Character count of product name (note original dataset typo `lenght`) |
| `product_description_lenght` | INTEGER | Character count of product description |
| `product_photos_qty` | INTEGER | Number of published product photos |
| `product_weight_g` | DOUBLE | Product weight in grams |
| `product_length_cm` | DOUBLE | Product length in cm |
| `product_height_cm` | DOUBLE | Product height in cm |
| `product_width_cm` | DOUBLE | Product width in cm |

**Gotchas**
- `product_category_name` values are in Portuguese — join `category_translation` (`LEFT JOIN`) to get English names (`product_category_name_english`).
- Some products have `NULL` `product_category_name` or no matching translation; use `COALESCE(product_category_name_english, product_category_name, 'unknown')`.
