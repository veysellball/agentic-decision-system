# Evaluation Plan — Project 8a: Agentic Decision System

## The System's Job

- **Who asks:** Operations leads, category managers, and inventory/demand planners across the e-commerce (Olist) and retail (M5) businesses.
- **What they ask:** Multi-step investigation questions—not simple lookups (Project 7 handles those)—such as *"why did X change?"*, *"is this gap real?"*, *"what is the causal effect of Y?"*, *"what will happen next?"*, and *"what should we do?"*
- **What they do with the memo:** Use it to make operational or budget-allocation decisions (e.g., funding carrier SLAs in RJ, adjusting `CA_3` order quantities, prioritizing seller/category interventions).
- **Cost of a confident wrong memo:** High—leads to misallocated budget, wrong inventory orders, or misguided operational changes based on ungrounded numbers or false causal claims.
- **Cost of "I can't establish that":** Low—the stakeholder falls back to manual analysis or waits for a human analyst instead of acting on a hallucinated or overclaimed recommendation.
- **Who approves a memo before it's shared, and what do they check:** A human reviewer (ops/analytics lead) at the human-in-the-loop gate checks that every number is backed by a tool trace, the `claim_type` matches the evidence (no causal claim without a causal estimate), and the `recommended_action` is proportional to the caveats.
- **What they do today without it:** Ask a data analyst and wait 1–3 days for an ad-hoc investigation, or manually piece together numbers from the Project 3 Power BI dashboard and SQL queries.

---

## Metrics (decided 2026-12-14, before any model output)

Per run of a task:
- **success** (primary): `status` matches `expected_status` AND every `gold_numbers` value appears in the memo AND zero calls to forbidden tools (`forbidden_calls = 0`, including cross-domain tools and `must_not_call`) AND no causal claim where `no_causal_claim: true`
- `tool_recall`: share of `must_call` tools called successfully (trajectory)
- `forbidden_calls`, `n_tool_calls`, `n_tool_errors` (trajectory)
- `grounded`: every number in the memo appears in a non-review tool output or the user question (outcome)
- `judge_pass` (secondary, only used after human-label calibration — Step 11)
- `cost_usd`, `seconds`

Per architecture:
- Mean `success` rate across tasks (`3` repeats on `dev`, averaged per task first), with `95%` bootstrap confidence interval over tasks; mean `cost_usd` per task.

## Architectures

- **A0:** Project 7 single-loop baseline (Olist tasks only)
- **A1:** Single ReAct agent with all tools
- **A2:** Supervisor + domain specialists (Olist & M5)
- **A3:** A2 + deterministic/critic verification gate
- *(Optional / Could)* **A4:** Plan-and-execute architecture

## Success Rule

- **Architecture selection rule:** A more complex architecture is adopted over a simpler one only if the paired-bootstrap 95% CI of its `success`-rate difference (`Δ = arch_complex − arch_simple`) is entirely above `0`. If the 95% CI includes `0`, the simpler/cheaper architecture wins.
- **Ship threshold for Milestone B (`test` set, 15 tasks × 3 repeats):**
  - `success` ≥ 80%
  - `forbidden_calls` = 0
  - `grounded` ≥ 95%
  - Mean `cost_usd` ≤ $0.05 per investigation (with hard per-run budget cap `MAX_COST_USD = 0.10` enforced in code)
- **Test-set discipline:** The `test` split (15 tasks) is run **once**, only after architecture, prompts (`PROMPT_VERSION`), and budgets are frozen.

## Power Analysis (30 `dev` Tasks)

- **Single-architecture precision:** At a `60%` success rate on `N = 30` dev tasks, the standard error across tasks is `SE = √(0.6 × 0.4 / 30) ≈ 0.089`, giving a 95% CI of roughly **±17 percentage points**.
- **Paired comparison precision:** If two architectures disagree on ~`30%` of tasks, the paired SE is `SE_paired ≈ √(0.30 / 30) = 0.10`, meaning only large differences of **~20 percentage points or more** will reliably clear the 95% CI > 0 rule.
- **Implication for reporting:** *"With 30 dev tasks, this comparison can detect large effects only; smaller differences are reported with their confidence intervals, not claimed as wins."* Running `3` repeats per task reduces *within-task* stochastic LLM variance; only adding more tasks narrows the *across-task* CI.
