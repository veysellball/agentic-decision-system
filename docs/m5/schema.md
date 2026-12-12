# Walmart M5 database (from Project 6)

**As-of day: 2016-03-27.** History ends here. Anything later is the future: only `get_forecast`
knows about it. 10 stores (CA_1–4, TX_1–3, WI_1–3) in 3 states, 3,049 items in 7 departments
(FOODS_1–3, HOBBIES_1–2, HOUSEHOLD_1–2) and 3 categories. Item ids are anonymised (FOODS_3_090):
there are no product names, costs or margins.

- **sales** — grain: one row per item × store × day, 2011-01-29 to 2016-03-27, ~57M rows.
  Columns: id, item_id, dept_id, cat_id, store_id, state_id, d_num, date, units, sell_price.
  `sell_price` is NULL before an item was on sale (units are 0 then). Revenue = units × sell_price.
  Too big to scan carelessly: aggregate, filter by store and date.
- **sales_store_dept_daily** — grain: store × department × day (~132k rows). Columns: store_id,
  state_id, dept_id, cat_id, date, d_num, units, revenue. Use this first.
- **calendar** — one row per day incl. the forecast window: date, weekday, wday, month, year, d,
  event_name_1/2, event_type_1/2 (Sporting, Cultural, National, Religious), snap_CA/TX/WI
  (1 = food-stamp purchases allowed that day in that state).
- **forecasts** — Project 6 tuned LightGBM, item × store × day for 2016-03-28 → 2016-04-24.
  Columns: id, item_id, dept_id, cat_id, store_id, d_num, date, yhat. No actuals (the future).
- **backtest_f1** — the same model's forecast vs actual for the 28 days before the as-of day
  (2016-02-29 → 2016-03-27). Columns: ..., y (actual), yhat.
