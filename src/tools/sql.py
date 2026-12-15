"""Project 7's guardrails, unchanged, plus a formatter. The model proposes SQL; this code decides."""
import threading

import duckdb
import pandas as pd
import sqlglot
from sqlglot import exp

from src.config import MAX_ROWS, OLIST_TIMEOUT_S


class BlockedQuery(Exception):
    """Raised when a query is refused before or during execution."""


FILE_FUNCTIONS = {
    "read_csv", "read_csv_auto", "read_parquet", "parquet_scan", "read_json", "read_json_auto",
    "read_ndjson", "read_text", "read_blob", "glob", "sniff_csv",
}


def _function_name(node: exp.Expression) -> str:
    return (node.name if isinstance(node, exp.Anonymous) else node.sql_name()).lower()


def validate_sql(sql: str) -> str:
    """Return the cleaned SQL if it is a single read-only query, else raise BlockedQuery."""
    sql = sql.strip().rstrip(";").strip()
    if not sql:
        raise BlockedQuery("Empty query.")
    try:
        statements = [s for s in sqlglot.parse(sql, read="duckdb") if s is not None]
    except sqlglot.errors.ParseError as e:
        raise BlockedQuery(f"Could not parse the SQL: {e}") from e
    if len(statements) != 1:
        raise BlockedQuery("Exactly one statement is allowed.")
    tree = statements[0]
    if not isinstance(tree, exp.Query):
        raise BlockedQuery(f"Only read-only SELECT queries are allowed (got {tree.key.upper()}).")
    for node in tree.find_all(exp.Func):
        if _function_name(node) in FILE_FUNCTIONS:
            raise BlockedQuery(f"Function {_function_name(node)}() is not allowed.")
    return sql


def run_sql(con: duckdb.DuckDBPyConnection, sql: str, timeout_s: float = OLIST_TIMEOUT_S,
            max_rows: int = MAX_ROWS) -> tuple[pd.DataFrame, bool]:
    """Validate, run with a timeout, return at most max_rows rows and a 'truncated' flag."""
    safe = validate_sql(sql)
    cur = con.cursor()                      # P8: one cursor per call; the server may run calls concurrently
    timer = threading.Timer(timeout_s, cur.interrupt)
    timer.start()
    try:
        df = cur.execute(f"SELECT * FROM ({safe}) AS q LIMIT {max_rows + 1}").df()
    except duckdb.InterruptException as e:
        raise BlockedQuery(f"Query exceeded {timeout_s}s and was stopped. Aggregate earlier, "
                           f"filter by store/date, or use a pre-aggregated table.") from e
    finally:
        timer.cancel()
        cur.close()
    return df.head(max_rows), len(df) > max_rows


def to_text(df: pd.DataFrame, truncated: bool) -> str:
    note = f"\n(Truncated: only the first {len(df)} rows are shown.)" if truncated else ""
    return df.to_csv(index=False, lineterminator="\n") + note
