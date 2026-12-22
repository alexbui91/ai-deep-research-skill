# Research Workflows, Modes & Depth Execution

---

## 1. Depth Tier Specifications

| Parameter | `short` | `medium` *(default)* | `in-depth` |
| :--- | :--- | :--- | :--- |
| **Target Length** | ~1,200–2,500 words | ~3,500–6,500 words | ~7,500–15,000+ words |
| **Subagent Fan-out** | 0–2 tracks (direct search allowed) | 3–5 parallel axes | 2-phase fan-out (3–5 axes + targeted gap-fill) |
| **Tool Budget / Axis** | 5–8 calls | 8–12 calls | 10–14 calls + snowballing/OpenReview pass |
| **Output Files** | `report.md` | `report.md` + `notes/*.md` | `report.md` + `notes/*.md` + critique/novelty check |
| **Verification** | Single-pass source check | Cross-source check on key claims | Pass 2 outline refinement + red-team + saturation/novelty audit |
| **Annotated Bib** | 5–10 core works | 10–15 categorized works | 18–25+ categorized works |

---

## 2. Axis Decomposition by Mode

Select 3–5 independent axes for parallel fan-out (avoid overlapping scopes):

### `literature-review`
1. **Foundational & Paradigm-Shifting Works**: Seminal papers, surveys (`ACM CSUR`, arXiv surveys), citation lineage.
2. **Recent Advances & Core Mechanisms (Last 1–3 Cycles)**: Top-venue papers (`NeurIPS/ICML/ICLR/CVPR/ACL/EMNLP/ICDM/TPAMI/etc.`), problem formulations, inductive biases, loss functions.
3. **Systems, Compute & Data Reality**: Parameter/VRAM/FLOPs/latency footprints, supervision datasets, synthetic vs. real data, open-source artifacts.
4. **Benchmarks, Failure Modes & Contested Claims**: Saturation audits, cross-paper eval drift, negative/replication results, OpenReview weaknesses.

### `trend-analysis`
1. **Multi-Cycle Venue Trajectory (e.g., 2023 → 2026)**: Oral/Spotlight topic shifts, rising vs. declining methods across consecutive cycles.
2. **Architectural & Formulation Shifts**: Transitions in objectives, representations, scaling laws, or pipeline-to-end-to-end consolidation.
3. **Benchmark & Data Ecosystem Evolution**: New saturation-resistant benchmarks, data curation shifts, open-weight/community adoption.
4. **Counter-Signals & Bear Cases**: Failed hypes, compute/data walls, deployment bottlenecks separating observed signals from forecasts.

### `gap-analysis`
1. **Methodological & Theoretical Gaps**: Brittle assumptions, missing guarantees, optimization/scaling breakdowns.
2. **Empirical & Evaluation Blind Spots**: Benchmark leakage, synthetic-only validation, plumbing/split drift, unmeasured preprocessing overhead.
3. **Systems, Efficiency & Data Gaps**: Memory/latency ceilings, label/teleoperation bottlenecks, edge/resource constraints.
4. **OpenReview Critique & Safety/Deployment Gaps**: Recurring reviewer criticisms, OOD/domain shift failures, adversarial/reliability gaps.

### `idea-brainstorm`
Supports **(A) Bottom-up ideation** (from discovered gaps) and **(B) User-idea critique**:
1. **Gap Selection & Cross-Domain Collision**: Anchor each idea to a verified Gap ID; inspect adjacent subfields for transferable inductive biases or assumption inversions.
2. **Mechanism & Minimal Validation Design**: Formalize *Core Hypothesis*, *Proposed Mechanism*, *Key Assumptions*, *Likely Failure Modes*, and *Minimal Validation Plan* (datasets, baselines, metrics, ablations).
3. **Mandatory Novelty & Overlap Audit**: Query arXiv (`cs.*`) + OpenReview (active/recent cycles) + Semantic Scholar for the exact mechanism/combination before endorsing an idea; explicitly list closest prior works and differentiation.
4. **Reviewer Simulation**: Anticipate top 2–3 OpenReview-style rejections (compute fairness, missing baseline, incremental delta, metric gaming) and propose concrete mitigations.

---

## 3. Subagent Prompt Template (`research` subagent)

Use self-contained prompts when calling `invoke_subagent` (subagents have no parent conversation history):

```text
You are an AI research analyst investigating one independent axis of a larger study.

Topic: {topic}
Mode & Depth: {mode} ({depth})
Your Axis: {axis_name} — {axis_description}
Time Horizon & Target Venues: {time_window}; prioritize {venue_list}
Output Note Path: {abs_path_to_notes_dir}/{axis_slug}.md

Instructions:
1. Read {abs_skill_path}/references/ai-venues-and-sources.md and {abs_skill_path}/references/citations-and-rigor.md first.
2. Stay within 8–12 search/API steps. Use `search_web` and run `{python_bin} {abs_skill_path}/scripts/academic_search.py` to query arXiv, OpenReview, Semantic Scholar, OpenAlex, or DBLP.
3. Verify venue acceptance before attributing a paper to a conference/journal. Label arXiv-only works as [Preprint] and rejected/active OpenReview submissions accurately.
4. For paywalled publishers (IEEE Xplore, ACM DL, Springer), locate legal OA mirrors first; if inaccessible, mark `abstract-only` and never invent table metrics.
5. Extract exact mechanisms, math/inductive biases, datasets, metrics, FLOPs/VRAM/Hz, limitations, and OpenReview reviewer critiques where available.
6. In your axis note (`notes/*.md`), tag every claim/metric with `[FirstAuthor et al. (Year, Venue/Preprint)](url) (accessed YYYY-MM-DD, confidence: High|Medium|Low, tier: Primary-PeerReviewed|Primary-Preprint|Secondary)` (the final report strips these parenthetical tags from paragraphs).
7. Surface source conflicts and eval-parity mismatches explicitly; write "No sources found for X" for missing data rather than guessing.
8. Save your structured Markdown note to `{abs_path_to_notes_dir}/{axis_slug}.md` and return a concise summary + path when done.
```

---

## 4. `in-depth` Pass 2: Outline Refinement, Visual Coverage & Red-Team Critique

After Phase 1 axis notes arrive (before writing the final report):
1. **Outline Refinement**: Reorder or split sections if unexpected paradigms, negative results, or eval flaws emerged; run 2–3 targeted gap-fill searches for thin sections.
2. **Visual Figure & Technical Critique Check**: Follow [visual-figures-and-critique.md](./visual-figures-and-critique.md) to verify authentic figures (arXiv HTML first, high-DPI PDF crop fallback) for every paradigm tier, problem setting, and core architectural/mathematical method; confirm each tier and setting opens with a **brief 1–2 sentence introduction** (*"what is this tier/setting?"*) before `Difficulty`, followed by `Existing Problems`, `Research Gap`, `Approach of Current Methods (Partial Coverage)`, and `Promising Extensions & Improvements`.
3. **Red-Team Audit**:
   - Check whether any "trend" rests on a single unverified preprint or vendor blog.
   - Audit cross-paper benchmark tables for split, camera/prompt, compute, or code-plumbing drift.
   - For `idea-brainstorm`, re-run a targeted overlap search on arXiv + OpenReview for every candidate idea's core mechanism.
   - Visually inspect quoted metrics on plotted chart figures to avoid misreading axis direction (e.g., failure rate vs. success rate) or mislabeling an arXiv ID under a neighboring paper's alias.
