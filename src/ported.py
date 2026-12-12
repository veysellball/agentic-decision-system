"""Code ported verbatim from earlier projects. Changes are marked with  # P8:
- ORDER_FACTS_SQL           <- Project 3 src/metrics.py   (P8: table `reviews` is `order_reviews` here)
- ANALYSIS_SQL ... aipw_att <- Project 4 src/causal.py    (P8: same rename)
Do not "improve" this file: it is the reconciled logic the earlier reports rest on.
"""
import re

import numpy as np
import pandas as pd

ORDER_FACTS_SQL = """
WITH items AS (
    SELECT
        oi.order_id,
        SUM(oi.price)                AS item_value,
        SUM(oi.freight_value)        AS freight_value,
        COUNT(*)                     AS n_items,
        COUNT(DISTINCT oi.seller_id) AS n_sellers,
        -- the category of the most expensive item represents the order
        arg_max(COALESCE(t.product_category_name_english,
                         p.product_category_name, 'unknown'), oi.price) AS main_category
    FROM order_items oi
    LEFT JOIN products p             ON oi.product_id = p.product_id
    LEFT JOIN category_translation t ON p.product_category_name = t.product_category_name
    GROUP BY oi.order_id
),
latest_review AS (
    -- some orders have several reviews: keep the most recent answer
    SELECT order_id, arg_max(review_score, review_answer_timestamp) AS review_score
    FROM order_reviews  -- P8: table `reviews` is `order_reviews` here
    GROUP BY order_id
),
base AS (
    SELECT
        o.order_id,
        c.customer_unique_id,
        c.customer_state,
        o.order_status,
        CAST(o.order_purchase_timestamp AS DATE)                      AS purchase_date,
        CAST(DATE_TRUNC('month', o.order_purchase_timestamp) AS DATE) AS purchase_month,
        o.order_status NOT IN ('canceled', 'unavailable')             AS is_valid_purchase,
        o.order_approved_at IS NOT NULL                               AS is_approved,
        o.order_delivered_carrier_date IS NOT NULL                    AS is_shipped,
        o.order_status = 'delivered'
            AND o.order_delivered_customer_date IS NOT NULL           AS is_delivered,
        -- day-level comparison: the promise is a DATE, not a timestamp (Project 1 fix)
        COALESCE(o.order_status = 'delivered'
                 AND CAST(o.order_delivered_customer_date AS DATE)
                     <= CAST(o.order_estimated_delivery_date AS DATE), FALSE) AS is_on_time,
        DATE_DIFF('day', CAST(o.order_purchase_timestamp AS DATE),
                         CAST(o.order_estimated_delivery_date AS DATE))       AS promised_days,
        COALESCE(i.item_value, 0)             AS item_value,
        COALESCE(i.freight_value, 0)          AS freight_value,
        i.n_items,
        i.n_sellers,
        COALESCE(i.main_category, 'unknown')  AS main_category,
        r.review_score
    FROM orders o
    JOIN customers c          ON o.customer_id = c.customer_id
    LEFT JOIN items i         ON o.order_id = i.order_id
    LEFT JOIN latest_review r ON o.order_id = r.order_id
),
with_first AS (
    SELECT
        *,
        is_on_time AND COALESCE(review_score >= 4, FALSE) AS is_good_order,
        -- computed over ALL history, before the window filter below
        MIN(CASE WHEN is_valid_purchase THEN purchase_date END)
            OVER (PARTITION BY customer_unique_id)        AS first_purchase_date
    FROM base
)
SELECT
    *,
    -- a customer's first purchase DAY, not first order_id (multi-seller baskets, Project 1 fix)
    is_valid_purchase AND purchase_date = first_purchase_date AS is_first_purchase
FROM with_first
WHERE purchase_date BETWEEN DATE '{start}' AND DATE '{end}'
"""

ANALYSIS_SQL = """
WITH geo AS (
    -- several rows per zip prefix: collapse to one point (grain!), drop points outside Brazil
    SELECT geolocation_zip_code_prefix AS zip,
           MEDIAN(geolocation_lat) AS lat,
           MEDIAN(geolocation_lng) AS lng
    FROM geolocation
    WHERE geolocation_lat BETWEEN -34 AND 6 AND geolocation_lng BETWEEN -74 AND -34
    GROUP BY 1
),
items AS (
    SELECT oi.order_id,
           COUNT(DISTINCT oi.seller_id) AS n_sellers,
           ANY_VALUE(oi.seller_id)      AS seller_id,
           COUNT(*)                     AS n_items,
           SUM(oi.price)                AS price,
           SUM(oi.freight_value)        AS freight,
           SUM(p.product_weight_g)      AS weight_g,
           arg_max(COALESCE(t.product_category_name_english,
                            p.product_category_name, 'unknown'), oi.price) AS category
    FROM order_items oi
    LEFT JOIN products p             ON oi.product_id = p.product_id
    LEFT JOIN category_translation t ON p.product_category_name = t.product_category_name
    GROUP BY 1
),
latest_review AS (
    SELECT order_id,
           arg_max(review_score, review_answer_timestamp)         AS review_score,
           arg_max(review_creation_date, review_answer_timestamp) AS review_created
    FROM order_reviews  -- P8: table `reviews` is `order_reviews` here
    GROUP BY 1
),
delivered AS (
    SELECT
        o.order_id,
        o.order_purchase_timestamp                                AS purchase_ts,
        CAST(o.order_purchase_timestamp AS DATE)                  AS purchase_date,
        CAST(o.order_delivered_customer_date AS DATE)             AS delivered_date,
        DATE_DIFF('day', CAST(o.order_purchase_timestamp AS DATE),
                         CAST(o.order_estimated_delivery_date AS DATE))   AS promised_days,
        DATE_DIFF('day', CAST(o.order_purchase_timestamp AS DATE),
                         CAST(o.order_delivered_customer_date AS DATE))   AS actual_days,
        -- > 0 means late; day-level comparison (Project 1 fix)
        DATE_DIFF('day', CAST(o.order_estimated_delivery_date AS DATE),
                         CAST(o.order_delivered_customer_date AS DATE))   AS days_late,
        c.customer_state,
        c.customer_zip_code_prefix  AS customer_zip,
        s.seller_state,
        s.seller_zip_code_prefix    AS seller_zip,
        i.seller_id, i.n_sellers, i.n_items, i.price, i.freight, i.weight_g, i.category,
        r.review_score,
        r.review_created
    FROM orders o
    JOIN customers c          ON o.customer_id = c.customer_id
    JOIN items i              ON o.order_id = i.order_id
    JOIN sellers s            ON i.seller_id = s.seller_id
    LEFT JOIN latest_review r ON o.order_id = r.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
),
seller_history AS (
    -- what was known about the seller from orders placed BEFORE this one
    SELECT order_id,
           COUNT(*) OVER w                          AS seller_prior_orders,
           AVG(CAST(days_late > 0 AS INTEGER)) OVER w AS seller_prior_late_rate,
           AVG(review_score) OVER w                 AS seller_prior_review
    FROM delivered
    WINDOW w AS (PARTITION BY seller_id ORDER BY purchase_ts
                 ROWS BETWEEN UNBOUNDED PRECEDING AND 1 PRECEDING)
)
SELECT
    d.*,
    h.seller_prior_orders, h.seller_prior_late_rate, h.seller_prior_review,
    d.days_late > 0                    AS is_late,
    d.review_score >= 4                AS good_review,
    d.customer_state = d.seller_state  AS same_state,
    2 * 6371 * ASIN(SQRT(
        POWER(SIN(RADIANS(gs.lat - gc.lat) / 2), 2)
        + COS(RADIANS(gc.lat)) * COS(RADIANS(gs.lat))
          * POWER(SIN(RADIANS(gs.lng - gc.lng) / 2), 2)
    ))                                 AS distance_km
FROM delivered d
JOIN seller_history h ON d.order_id = h.order_id
LEFT JOIN geo gc ON d.customer_zip = gc.zip
LEFT JOIN geo gs ON d.seller_zip = gs.zip
WHERE d.purchase_date BETWEEN DATE '{start}' AND DATE '{end}'
"""

REGIONS = {
    "N":  ["AC", "AM", "AP", "PA", "RO", "RR", "TO"],
    "NE": ["AL", "BA", "CE", "MA", "PB", "PE", "PI", "RN", "SE"],
    "CO": ["DF", "GO", "MS", "MT"],
    "SE": ["ES", "MG", "RJ", "SP"],
    "S":  ["PR", "RS", "SC"],
}
STATE_TO_REGION = {s: r for r, states in REGIONS.items() for s in states}

NUMERIC_CONFOUNDERS = [
    "log_distance", "same_state", "promised_days", "log_freight", "freight_share",
    "log_price", "log_weight", "n_items",
    "seller_prior_late_rate", "seller_prior_review", "log_seller_prior_orders", "seller_is_new",
]


def _safe(name: str) -> str:
    return re.sub(r"\W+", "_", name).strip("_").lower()


def prepare(raw: pd.DataFrame, top_categories: int = 15) -> tuple[pd.DataFrame, list[str]]:
    """Filter to the analysis population and encode confounders.
    Returns the table and the full list of adjustment columns."""
    df = raw[(raw["n_sellers"] == 1)
             & raw["review_score"].notna()
             & raw["distance_km"].notna()].copy()

    df["is_late"] = df["is_late"].astype(bool)
    df["good_review"] = df["good_review"].astype(int)
    df["seller_is_new"] = (df["seller_prior_orders"] == 0).astype(int)
    for col in ["seller_prior_late_rate", "seller_prior_review"]:
        df[col] = df[col].fillna(df[col].mean())      # new sellers: neutral value + the flag above
    df["weight_g"] = df["weight_g"].fillna(df["weight_g"].median())

    df["log_distance"] = np.log1p(df["distance_km"])
    df["log_freight"] = np.log1p(df["freight"])
    df["log_price"] = np.log1p(df["price"])
    df["log_weight"] = np.log1p(df["weight_g"])
    df["log_seller_prior_orders"] = np.log1p(df["seller_prior_orders"])
    df["freight_share"] = df["freight"] / (df["price"] + df["freight"])
    df["same_state"] = df["same_state"].astype(int)

    df["region"] = df["customer_state"].map(STATE_TO_REGION)
    top = df["category"].value_counts().index[:top_categories]
    df["category_grp"] = df["category"].where(df["category"].isin(top), "other")
    df["purchase_month"] = df["purchase_date"].dt.strftime("%Y_%m")

    dummies = pd.get_dummies(df[["region", "category_grp", "purchase_month"]],
                             prefix=["region", "cat", "month"], drop_first=True, dtype=int)
    dummies.columns = [_safe(c) for c in dummies.columns]
    df = pd.concat([df, dummies], axis=1)

    confounders = NUMERIC_CONFOUNDERS + list(dummies.columns)
    return df, confounders


def smd(df: pd.DataFrame, cols: list[str], treat: str, weights=None) -> pd.Series:
    """Standardized mean difference (treated − control) / pooled SD, optionally weighted."""
    w = np.ones(len(df)) if weights is None else np.asarray(weights)
    t = df[treat].to_numpy(bool)
    out = {}
    for c in cols:
        x = df[c].to_numpy(float)
        m1, m0 = np.average(x[t], weights=w[t]), np.average(x[~t], weights=w[~t])
        v1, v0 = x[t].var(), x[~t].var()            # unweighted SDs as the common yardstick
        out[c] = (m1 - m0) / np.sqrt((v1 + v0) / 2) if v1 + v0 > 0 else 0.0
    return pd.Series(out)


def ipw_weights(t: np.ndarray, ps: np.ndarray, target: str = "att") -> np.ndarray:
    if target == "att":
        return np.where(t, 1.0, ps / (1 - ps))
    if target == "ate":
        return np.where(t, 1 / ps, 1 / (1 - ps))
    raise ValueError(target)


def weighted_diff(y: np.ndarray, t: np.ndarray, w: np.ndarray) -> float:
    return np.average(y[t], weights=w[t]) - np.average(y[~t], weights=w[~t])


def effective_sample_size(w: np.ndarray) -> float:
    return w.sum() ** 2 / (w ** 2).sum()


def aipw_att(y: np.ndarray, t: np.ndarray, ps: np.ndarray, m0: np.ndarray) -> float:
    """Doubly robust ATT: IPW applied to the residuals of an outcome model fitted on controls."""
    return weighted_diff(y - m0, t, ipw_weights(t, ps, "att"))
