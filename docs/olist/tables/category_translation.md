# category_translation

**Grain:** one row per Portuguese product category name.
**Keys:** `product_category_name` (PK).

| Column | Type | Meaning |
|---|---|---|
| `product_category_name` | VARCHAR | Category name in Portuguese (joins to `products.product_category_name`) |
| `product_category_name_english` | VARCHAR | Category name in English |

**Gotchas**
- Always `LEFT JOIN` from `products` so products with `NULL` or unmapped categories are not dropped.
