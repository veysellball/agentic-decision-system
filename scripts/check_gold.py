"""Reconcile the eval set with the data: every gold number must appear in its gold query's output.
Run after editing tasks.jsonl and after rebuilding a database.   python -m scripts.check_gold"""
import json

from src.checks import matches_any, numbers_in
from src.config import EVALS, M5_DB, M5_TIMEOUT_S, OLIST_DB, OLIST_TIMEOUT_S
from src.db import connect_readonly
from src.evaluate import load_tasks
from src.tools import m5, olist, sql

TOOLS = {
    "monthly_kpis": olist.monthly_kpis,
    "decompose_change": olist.decompose_change,
    "estimate_late_delivery_effect": olist.estimate_late_delivery_effect,
    "get_forecast": m5.get_forecast,
    "decompose_sales_change": m5.decompose_sales_change,
}


def main():
    cons = {"olist": connect_readonly(OLIST_DB), "m5": connect_readonly(M5_DB)}
    timeouts = {"olist": OLIST_TIMEOUT_S, "m5": M5_TIMEOUT_S}
    bad = 0
    for t in load_tasks(EVALS / "tasks.jsonl"):
        outputs = []
        for q in t.get("gold_queries", []):
            if "sql" in q:
                df, _ = sql.run_sql(cons[q["db"]], q["sql"], timeouts[q["db"]])
                outputs.append(sql.to_text(df, False))
            else:
                args = q.get("args", {})
                if q["tool"] == "compare_rates":
                    res = olist.compare_rates(
                        cons["olist"],
                        args["metric"],
                        olist.Segment(**args["a"]),
                        olist.Segment(**args["b"]),
                    )
                else:
                    res = TOOLS[q["tool"]](cons[q["db"]], **args)
                outputs.append(res.to_csv(index=False) if hasattr(res, "to_csv") else json.dumps(res, default=str))
        pool = [x for o in outputs for x in numbers_in(o)]
        missing = [g for g in t.get("gold_numbers", []) if not any(matches_any(m, [g]) for m in pool)]
        if missing:
            bad += 1
            print(f"{t['id']}: gold {missing} not found in its gold query output")
    print("all gold numbers reconcile" if not bad else f"{bad} task(s) to fix")


if __name__ == "__main__":
    main()
