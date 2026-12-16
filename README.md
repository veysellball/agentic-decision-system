# Agentic Decision System

![Status: In Progress](https://img.shields.io/badge/Status-In%20Progress-yellow)
![Python 3.12](https://img.shields.io/badge/Python-3.12-blue)
![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1f425f)
![MCP](https://img.shields.io/badge/Protocol-MCP-6e40c9)

> **When is a team of agents worth it, and how would we know?**  
> An end-to-end **multi-agent decision system** that investigates business questions across **two company data sources** — **Olist e-commerce operations** and **Walmart M5 retail demand (~59M rows)** — exposed via **MCP servers**, orchestrated with **LangGraph**, gated by **human-in-the-loop approval**, and evaluated like an A/B test.

---

## Project Status: In Progress

This repository is actively under development as the capstone **Project 8 (Milestone A)** of my Data Science & AI Engineering portfolio.

### Planned Deliverables & Milestones
- [x] **Step 0:** Repository & modular project structure
- [x] **Data & Knowledge Base:** DuckDB warehouses for Olist (`~72 MB`) and M5 (`~670 MB`, 57M+ rows) + tuned LightGBM forecast exports (`as-of 2016-03-27`)
- [x] **Evaluation set & pre-registered plan:** 45 investigation tasks (30 `dev` / 15 `test`), each gold number tied to its gold query; metrics, success rule and power analysis fixed in [`reports/eval_plan.md`](reports/eval_plan.md) before any model output
- [x] **Olist tools:** guardrailed read-only SQL (`sqlglot`), knowledge-base search, and Olist analysis tools (KPIs, change decomposition, two-proportion test, late-delivery effect, review search) with a synthetic-fixture test suite
- [ ] **M5 tools** (forecast lookup, sales-change decomposition)
- [ ] **MCP Servers:** Two isolated Model Context Protocol servers (`olist` & `m5`) with least-privilege tool schemas, SQL guardrails, row caps, and timeouts
- [ ] **LangGraph Architectures:**
  - `A0`: Hand-written single-loop baseline (carried over from Project 7)
  - `A1`: ReAct agent with MCP tools
  - `A2`: Supervisor + Specialist agents with typed Pydantic hand-offs
  - `A3`: Critic / Reflection architecture + Human-in-the-Loop (`interrupt` / `Command(resume=...)`) approval gate
- [ ] **3-Level Agent Evaluation:** Tool → Trajectory → Outcome evaluation on 45 investigation tasks, calibrated LLM-as-judge (Cohen's $\kappa$), paired bootstrap / McNemar tests, and cost–accuracy Pareto analysis
- [ ] **Security & Observability:** Red-team prompt injection suite in CI (OWASP LLM01/LLM06) + Langfuse tracing for node-level cost and latency
- [ ] **Documentation:** Architecture Decision Records (ADRs), architecture diagram, and human-approved investigation demo

> `scripts/check_gold.py` (gold-answer reconciliation) already imports the deterministic checks, the eval loader and the M5 tools; it runs once those modules land in the next steps. The tool tests run today: `python -m pytest`.

---

## Tech Stack
- **Orchestration & Agents:** `langgraph`, `langchain-core`, `langchain-openai`, `langchain-mcp-adapters`, `mcp`
- **Data & Analytics:** `duckdb`, `pandas`, `pyarrow`, `lightgbm`, `scipy`, `statsmodels`
- **Observability & Evaluation:** `langfuse`, `pydantic`, `pytest`

---

## Repository Structure

```text
agentic-decision-system/
├── data/                          # Gitignored raw CSVs, DuckDBs, and SQLite checkpoints
├── docs/                          # Knowledge base (Olist & M5 schemas, metrics, glossary)
├── evals/                         # 45-task eval set, red-team suite, and human labels
├── baselines/p7/                  # Project 7 single-loop baseline (A0)
├── servers/                       # MCP servers (Olist & M5)
├── src/
│   ├── tools/                     # Guardrailed SQL, statistical, and causal (AIPW) tools
│   └── graphs/                    # LangGraph architectures (ReAct, Supervisor, Critic, HITL)
├── scripts/                       # Evaluation, calibration, and reporting scripts
├── tests/                         # Unit, integration, and CI red-team tests
├── reports/                       # Eval plan, architecture comparison report, ADRs
└── .github/workflows/             # CI pipeline
```

---

## Data Privacy Note
Olist and Walmart M5 are public benchmark datasets, so sending execution traces to a hosted observability service (Langfuse Cloud) is safe for this portfolio project. In a production enterprise setting, trace routing and data residency would be an explicit architectural decision.
