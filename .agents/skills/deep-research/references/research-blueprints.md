# Adaptable Research Blueprints

The `example_prompts/` archetypes define our target **technical rigor, table-first structure, systems/eval audits, and bibliography standards**. Treat them as **modular blueprints**, not rigid scripts: swap domain columns, evaluation metrics, and venue filters to match the user's exact topic.

---

## Blueprint A — Deep Technical / Architecture Investigation
*Best for: single paradigm, model family, loss/operator, or inference/training technique (e.g., state-space models, test-time compute, speculative decoding, KV-cache compression).*

**Core Sections & Tables:**
1. **Core Thesis & Paradigm Shift**: What bottleneck this resolves, how it departs from prior baselines, and why it matters now.
2. **Architectural & Algorithmic Mechanics**: Pipeline, mathematical formulation, training objective, data curation, and inference behavior—explaining *why* design choices beat alternatives.
3. **Empirical Performance & Benchmarks**: Exact baselines, datasets, metrics, compute parity, and benchmark saturation / data contamination flags.
4. **Compute, Memory & Systems Reality**: FLOPs, VRAM footprint, total vs. active parameters, latency/throughput bottlenecks, hardware dependencies.
5. **Failure Modes, Limitations & Counter-Evidence**: Edge cases, scaling cliffs, negative replication results.
6. **Open Problems & Next Frontier**: Unresolved bottlenecks and promising directions.
- **Mandatory Matrix**: Target approach vs. 2–4 alternatives across Architecture/Mechanism, Compute/VRAM Cost, Empirical Gains, Strengths, and Limitations.

---

## Blueprint B — Application-Driven Operational-to-Academic Synthesis
*Best for: translating real-world physical, sensor, clinical, industrial, or deployment failures into formal ML problem settings and publishable formulations (e.g., harsh-environment CV, low-resource clinical NLP, fraud/anomaly detection on streaming graphs, industrial inspection).*

**Core Sections & Tables:**
1. **Problem Settings Taxonomy (Mandatory Table)**: 8–12 distinct operational settings where clean/closed-set baselines fail.
   - Columns: **Problem Setting**, **Physical / Operational Failure Mode**, **Core Academic Hypothesis & Inductive Bias**, **Key Datasets & Metrics**, **Representative Papers**.
2. **Anatomy of Operational-to-Academic Novelty**: Contrast **naive pipeline stacking** (chaining separate preprocessors/postprocessors, compounding latency and error) against **end-to-end task-driven formulations** (joint objectives, physics/domain-guided priors, frequency/domain disentanglement, test-time adaptation).
3. **Architectural Mechanics vs. Modern Baselines**: How domain modules integrate with current real-time, foundation, or open-vocabulary baselines.
4. **Evaluation Flaws & Reproducibility**: Domain-specific metrics beyond headline averages, synthetic-to-real transfer gaps, unfair parameter budgets, missing preprocessing latency.
5. **Unresolved Bottlenecks & Paper Opportunities**: High-leverage intersections (e.g., compounding degradations, source-free continual adaptation).
- **Second Mandatory Matrix**: **Architectural & Systems Trade-off Table** (Paradigm Design × Parameter Overhead × Latency/FPS Impact × Supervision Requirements × Real-World Generalization).

---

## Blueprint C — Multi-Tier Paradigm & Systems Comparison
*Best for: competing architectural paradigms across deployment constraints or embodiments (e.g., geometric/symbolic vs. VLM-hybrid vs. end-to-end foundation policies; RAG vs. long-context vs. agentic memory; 1-hand vs. 2-hand robotics; edge vs. cloud).*

**Core Sections & Tables:**
1. **Multi-Tier Paradigm Stack Comparison (Mandatory Table 1)**: Paradigm Tier × Input/Intermediate Representation × Output/Action Space × Generalization × Control Frequency/Latency × Data/Supervision × Embodiment/Deployment Readiness × Representative Models.
2. **Domain Problem Settings Taxonomy (Mandatory Table 2)**: Operational failure modes mapped to academic mechanisms, datasets, and papers.
3. **Scaling / Coupling Bottleneck Analysis**: Why simpler stacks degrade under higher dimensionality, coordination coupling, long horizons, or strict latency budgets.
4. **Representation, Compute & Data Reality**: Perception/context encoding, decoding/action heads, real vs. synthetic data, single-GPU (e.g., 24 GB VRAM) fine-tuning feasibility.
5. **Benchmark Saturation & Plumbing-Drift Audit**: Flag saturated suites, incompatible splits/code-plumbing shifts across identical checkpoints, missing preprocessing latency, and undisclosed human-in-the-loop (HITL) intervention.
- **Decision Matrix**: When to choose each tier by task complexity, novelty, cycle-time/latency budget, and GPU/data budget.

---

## Blueprint D — Multi-Cycle Trend, Gap & Ideation Synthesis
*Best for: `trend-analysis`, `gap-analysis`, and `idea-brainstorm` requests.*

**Core Sections & Tables:**
1. **Multi-Cycle Trajectory Table**: Cycle/Year × Rising Themes × Plateauing/Superseded Approaches × Benchmark/Eval Shifts × Key Catalyst Papers.
2. **Observed Signals vs. Forecasts**: Explicitly separate measured signals (Oral/Spotlight density, citation velocity, open-weight adoption, saturation curves) from analyst/author projections.
3. **Evidence-Linked Gap Matrix**: Gap ID × Category (`Methodological`, `Empirical/Eval`, `Systems`, `Safety/Deployment`) × Concrete Evidence (Paper limitation / OpenReview critique / Negative result) × Severity.
4. **Novelty-Checked Idea Cards**: Core Hypothesis, Gap Addressed, Proposed Mechanism, Key Assumptions, Likely Failure Modes, Minimal Validation Plan (datasets, baselines, metrics, ablations), Overlap Check (closest arXiv/OpenReview works), Anticipated Reviewer Objections.

---

## Adapting Blueprints to Any Topic

- **Change columns to fit the field:** For NLP/LLM tasks replace *Action Head / Hz* with *Decoding / Context Window / Tokens-per-sec / Tool-Use Loop*; for Graph/Data Mining replace *Sensor Degradation* with *Dynamic Topology / Heterophily / Label Sparsity / Scalability*.
- **Keep the invariants:** Every adapted report still retains (1) expert depth without textbook padding, (2) operational/theoretical failure mode → inductive bias mapping, (3) **brief per-tier/per-setting introduction** (*"What is this tier/setting?"*) followed by **5-part technical critiques** (`Difficulty`, `Existing Problems`, `Research Gap`, `Approach of Current Methods [Partial Coverage]`, `Promising Extensions & Improvements`), (4) **authentic, visually verified paper figures** where open-access sources exist (see [visual-figures-and-critique.md](./visual-figures-and-critique.md)), (5) compute/data/eval reality checks, (6) structured comparative matrices, and (7) a categorized, annotated bibliography.
