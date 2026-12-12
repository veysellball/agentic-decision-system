import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OLIST_RAW = DATA / "raw" / "olist"
M5_RAW = DATA / "raw" / "m5"
P6_EXPORTS = DATA / "raw" / "p6_exports"
# env overrides let tests point the servers at small fixture databases
OLIST_DB = Path(os.getenv("OLIST_DB", DATA / "olist.duckdb"))
M5_DB = Path(os.getenv("M5_DB", DATA / "m5.duckdb"))
DOCS = ROOT / "docs"
EVALS = ROOT / "evals"
CHECKPOINTS = DATA / "checkpoints.sqlite"

# --- models: one place. Check the pricing page; write the date in the README. ---
MODELS = {"cheap": "gpt-4o-mini", "strong": "gpt-4o"}
PRICES = {"gpt-4o-mini": (0.15, 0.60), "gpt-4o": (2.50, 10.00)}   # $ per 1M tokens (in, out)

# --- tool guardrails ---
MAX_ROWS = 200
OLIST_TIMEOUT_S = 10
M5_TIMEOUT_S = 20
M5_AS_OF_D = 1885            # the system's "today" = 2016-03-27 (Project 6 fold F2 cutoff)
OLIST_WINDOW = ("2017-01-01", "2018-08-31")   # same window as Projects 3 and 4

# --- agent budgets ---
MAX_TOOL_CALLS = 8           # per specialist run
MAX_SUPERVISOR_TURNS = 5
MAX_REVISIONS = 1
MAX_COST_USD = 0.10          # per investigation; the supervisor stops delegating above it
RECURSION_LIMIT = 60         # LangGraph's own hard stop

PROMPT_VERSION = "a1"        # bump on EVERY prompt, docs or tool-description change
