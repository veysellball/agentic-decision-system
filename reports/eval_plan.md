# Evaluation Plan — Project 8a: Agentic Decision System

## The System's Job

- **Who asks:** Operations leads, category managers, and inventory/demand planners across the e-commerce (Olist) and retail (M5) businesses.
- **What they ask:** Multi-step investigation questions—not simple lookups (Project 7 handles those)—such as *"why did X change?"*, *"is this gap real?"*, *"what is the causal effect of Y?"*, *"what will happen next?"*, and *"what should we do?"*
- **What they do with the memo:** Use it to make operational or budget-allocation decisions (e.g., funding carrier SLAs in RJ, adjusting `CA_3` order quantities, prioritizing seller/category interventions).
- **Cost of a confident wrong memo:** High—leads to misallocated budget, wrong inventory orders, or misguided operational changes based on ungrounded numbers or false causal claims.
- **Cost of "I can't establish that":** Low—the stakeholder falls back to manual analysis or waits for a human analyst instead of acting on a hallucinated or overclaimed recommendation.
- **Who approves a memo before it's shared, and what do they check:** A human reviewer (ops/analytics lead) at the human-in-the-loop gate checks that every number is backed by a tool trace, the `claim_type` matches the evidence (no causal claim without a causal estimate), and the `recommended_action` is proportional to the caveats.
- **What they do today without it:** Ask a data analyst and wait 1–3 days for an ad-hoc investigation, or manually piece together numbers from the Project 3 Power BI dashboard and SQL queries.
