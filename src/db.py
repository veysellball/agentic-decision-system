"""Build the two databases once; afterwards the agents only ever get read-only connections."""
from pathlib import Path

import duckdb

from src.config import M5_AS_OF_D, M5_DB, M5_RAW, OLIST_DB, OLIST_RAW, OLIST_WINDOW, P6_EXPORTS
from src.ported import ANALYSIS_SQL, ORDER_FACTS_SQL

OLIST_TABLES = {
    "orders": "olist_orders_dataset.csv",
    "customers": "olist_customers_dataset.csv",
    "order_items": "olist_order_items_dataset.csv",
    "order_payments": "olist_order_payments_dataset.csv",
    "order_reviews": "olist_order_reviews_dataset.csv",
    "products": "olist_products_dataset.csv",
    "sellers": "olist_sellers_dataset.csv",
    "category_translation": "product_category_name_translation.csv",
    "geolocation": "olist_geolocation_dataset.csv",      # P8: the causal tool needs distances
}


def build_olist(raw: Path = OLIST_RAW, db_path: Path = OLIST_DB) -> None:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    for name, file in OLIST_TABLES.items():
        con.execute(f"CREATE OR REPLACE TABLE {name} AS "
                    f"SELECT * FROM read_csv_auto('{(raw / file).as_posix()}')")
    start, end = OLIST_WINDOW
    # derived tables: built by YOUR reconciled code, read by the tools
    con.execute(f"CREATE OR REPLACE TABLE order_facts AS {ORDER_FACTS_SQL.format(start=start, end=end)}")
    con.execute(f"CREATE OR REPLACE TABLE causal_base AS {ANALYSIS_SQL.format(start=start, end=end)}")
    con.close()


def build_m5(raw: Path = M5_RAW, exports: Path = P6_EXPORTS, db_path: Path = M5_DB,
             as_of_d: int = M5_AS_OF_D) -> None:
    """~59M rows in, only the history up to the as-of day is stored: the agent can't peek at the future."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(str(db_path))
    r = raw.as_posix()
    con.execute(f"CREATE OR REPLACE TABLE calendar AS SELECT * FROM read_csv_auto('{r}/calendar.csv')")
    con.execute(f"""
        CREATE OR REPLACE TABLE sales AS
        WITH long AS (
            UNPIVOT (SELECT * FROM read_csv_auto('{r}/sales_train_evaluation.csv'))
            ON COLUMNS('^d_[0-9]+$') INTO NAME d VALUE units
        )
        SELECT l.id, l.item_id, l.dept_id, l.cat_id, l.store_id, l.state_id,
               CAST(substr(l.d, 3) AS INTEGER) AS d_num, c.date, CAST(l.units AS INTEGER) AS units,
               p.sell_price
        FROM long l
        JOIN calendar c ON c.d = l.d
        LEFT JOIN read_csv_auto('{r}/sell_prices.csv') p
               ON p.store_id = l.store_id AND p.item_id = l.item_id AND p.wm_yr_wk = c.wm_yr_wk
        WHERE CAST(substr(l.d, 3) AS INTEGER) <= {as_of_d}
    """)
    # small pre-aggregated table: most questions never need the 57M-row table
    con.execute("""
        CREATE OR REPLACE TABLE sales_store_dept_daily AS
        SELECT store_id, state_id, dept_id, cat_id, date, d_num,
               SUM(units) AS units, SUM(units * COALESCE(sell_price, 0)) AS revenue
        FROM sales GROUP BY ALL
    """)
    e = exports.as_posix()
    items = "SELECT DISTINCT id, item_id, dept_id, cat_id, store_id FROM sales"
    # F2 = the 28 days after the as-of day: the forecast the system serves. NO actuals stored.
    con.execute(f"""
        CREATE OR REPLACE TABLE forecasts AS
        SELECT i.id, i.item_id, i.dept_id, i.cat_id, i.store_id, f.d_num, c.date, f.yhat
        FROM read_parquet('{e}/pred_lgbm_tuned_F2.parquet') f
        JOIN ({items}) i USING (id)
        JOIN calendar c ON c.d = 'd_' || f.d_num
    """)
    # F1 = the 28 days BEFORE the as-of day: forecast vs actual, used for error bands
    con.execute(f"""
        CREATE OR REPLACE TABLE backtest_f1 AS
        SELECT i.id, i.item_id, i.dept_id, i.cat_id, i.store_id, f.d_num, c.date, f.y, f.yhat
        FROM read_parquet('{e}/pred_lgbm_tuned_F1.parquet') f
        JOIN ({items}) i USING (id)
        JOIN calendar c ON c.d = 'd_' || f.d_num
    """)
    con.close()


def connect_readonly(db_path: Path) -> duckdb.DuckDBPyConnection:
    """The ONLY connection the agents get (same three locks as Project 7)."""
    return duckdb.connect(str(db_path), read_only=True,
                          config={"enable_external_access": False, "lock_configuration": True})
