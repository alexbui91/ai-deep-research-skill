# GEMINI.md — Deep Research Skill Development Guide

This repository develops an Antigravity-native **Deep Research Skill** specialized for **AI/ML academic research**: systematic literature reviews, multi-cycle trend synthesis, evidence-backed research gap definition, and rigorous idea analysis & brainstorming.

---

## 1. Repository Layout & Reference Policy

- `reference_repos/` — **Read-only** upstream reference implementations used for design patterns and evaluation ideas. Do **not** modify files inside `reference_repos/`.
  - `reference_repos/deep-research/`: Antigravity-native subagent orchestration (`research` / `browser`), straggler handling, primary-source verification, concise tool budgets, and Artifact Directory output.
  - `reference_repos/cc_skills_deep_research/`: Dual-output structure (synthesized report + per-axis notes), inline citation discipline (`URL`, access date, confidence ladder, source tiering), conflict surfacing, `deep` mode outline refinement + red-team critique pass, progressive `references/` loading, and adversarial `evals/evals.json`.
  - `reference_repos/Deep-Research-skills/`: Two-phase outline-then-investigate workflow, structured YAML/JSON schema extraction (`outline.yaml`, `fields.yaml`) with Python schema validation (`tests/test_validate_json_schemas.py`), resume-friendly batching, and domain search-module routing.
- `example_prompts/` — **Read-only** canonical user prompt benchmarks defining the expected technical rigor, table schemas, systems/eval audits, and bibliography format across domains:
  - `example_prompts/general_ai.md`: Deep single-topic/technology technical investigation (mechanisms, math, compute/VRAM/FLOPs reality, failure modes, comparison table, annotated bibliography).
  - `example_prompts/application_driven.md`: Application-driven research synthesis (translating real-world operational/sensor failures into formal problem settings, inductive biases, and end-to-end formulations rather than naive pipeline stacking; mandatory Problem Settings Taxonomy & Systems Trade-off tables).
  - `example_prompts/robotics_cv.md`: Multi-tier paradigm & embodiment synthesis (Pure CV vs. VLM-hybrid vs. End-to-End VLA; 1-hand vs. 2-hand; action heads/Hz/VRAM; benchmark saturation & plumbing-drift audits).
- **Target output**: Build the new skill cleanly at the repository root (or `.agents/skills/deep-research/` for workspace auto-discovery) following Antigravity's customization spec (`SKILL.md`, `references/`, `scripts/`, `assets/`, `evals/`, `tests/`).

---

## 2. Core Research Workflows (First-Class Modes)

Every design decision in the skill must prioritize these four interconnected AI research workflows:

1. **Literature Review & Taxonomy (`literature-review`)**
   - Map foundational works, paradigm-shifting papers, recent advances (last 1–3 conference cycles), key labs/authors, and existing survey/meta-analysis papers.
   - Build structured comparative taxonomies: problem formulation, operational/physical failure mode -> mathematical hypothesis & inductive bias, architecture/method family, action/output space, data/supervision & compute requirements (FLOPs, VRAM, active params, latency/Hz), benchmarks, and limitations.
   - Analyze how strong papers achieve end-to-end task-driven formulations instead of naive pipeline stacking.
2. **Field Trend Synthesis (`trend-analysis`)**
   - Track macro and micro trajectories across consecutive venue cycles (e.g., 2023 -> 2026) rather than extrapolating from single viral preprints.
   - Distinguish **Observed Signals** (publication volume shifts, Oral/Spotlight themes, benchmark saturation, open-source adoption) from **Forecasts/Speculation**.
   - Surface paradigm transitions (what is rising, plateauing, or being superseded and *why*).
3. **Research Gap Definition (`gap-analysis`)**
   - Categorize gaps systematically across concrete axes:
     - *Methodological & Theoretical* (brittle assumptions, lack of guarantees, scaling breakdowns)
     - *Empirical & Evaluation* (benchmark leakage/saturation, missing stress tests, reproducibility failures, conflicting results)
     - *Systems & Efficiency* (compute/memory bottlenecks, latency, data scarcity/label cost)
     - *Safety, Alignment & Deployment* (robustness, OOD generalization, domain shift, real-world failure modes)
   - Every gap must link to explicit evidence (paper limitation sections, OpenReview reviewer critiques, negative results, or benchmark failures).
4. **Idea Analysis & Brainstorming (`idea-brainstorm`)**
   - Generate and stress-test new research ideas anchored directly to verified gaps.
   - Support two entry points: (a) **Bottom-up ideation** from discovered gaps/cross-domain collisions, and (b) **User-proposed idea critique** (novelty audit, feasibility check, differentiation).
   - Run an explicit **Novelty & Overlap Check** against arXiv, OpenReview, and recent proceedings before endorsing an idea.
   - Output structured idea cards: *Core Hypothesis*, *Gap Addressed*, *Proposed Mechanism*, *Key Assumptions*, *Likely Failure Modes*, *Minimal Validation Plan* (datasets, baselines, metrics, ablations), and *Anticipated Reviewer Objections*.

---

## 3. Target Skill Architecture (Antigravity-Native)

Follow progressive disclosure so context budgets remain lean:

- **`SKILL.md`**: Orchestration entrypoint — intent/mode routing, depth selection (`Quick`, `Standard`, `Deep`), parallel subagent fan-out rules, budget/straggler handling, and synthesis invariants.
- **`references/`** (loaded on demand per mode/step):
  - `ai-venues-and-sources.md`: Venue tiers, URL patterns, API endpoints, and search query templates (Section 4).
  - `literature-review.md`: Axis definitions, paper extraction schema, and taxonomy templates.
  - `trend-analysis.md`: Multi-cycle signal tracking, paradigm-shift analysis, and signal-vs-forecast rules.
  - `gap-analysis.md`: Gap taxonomy, OpenReview/rebuttal critique mining, and conflict-surfacing protocol.
  - `idea-brainstorm.md`: Ideation frameworks (cross-pollination, assumption inversion, bottleneck removal), novelty verification, and scoring rubric.
  - `citations-and-rigor.md`: Academic citation format, venue/peer-review tiering, confidence ladder, and anti-hallucination rules.
  - `researcher-prompt.md` & `synthesizer-prompt.md`: Self-contained subagent prompt templates.
- **`assets/`**: Report templates for each mode + structured paper/gap/idea summary tables.
- **`scripts/`**: Optional deterministic helpers (e.g., arXiv / OpenReview / Semantic Scholar / OpenAlex API query & metadata normalizers, BibTeX/JSON schema validators).
- **`evals/` & `tests/`**: Adversarial evals and automated validation scripts.

### Antigravity Execution Mapping

Translate patterns from `reference_repos/` into Antigravity's native capabilities (do **not** hardcode Claude/Codex-only tool names like `WebSearch`, `WebFetch`, `AskUserQuestion`, `ultrathink`, or `ultracode` in skill instructions):

- **Web & Literature Search**: `search_web` for discovery; `run_command` (e.g., `curl` or Python scripts querying public academic APIs like arXiv, OpenReview, Semantic Scholar, OpenAlex, DBLP, ACL Anthology) for structured metadata & PDF/text inspection; `browser` subagent only when pages require JS rendering or interactive navigation (and never to bypass CAPTCHAs or paywalls).
- **Parallel Fan-Out**: `invoke_subagent` with `research` (or specialized read/search subagents) for independent axes (3–5 concurrent tracks by default; cap concurrency on slow models; cancel stalled stragglers rather than blocking indefinitely).
- **Scoping & Clarification**: `ask_question` (or concise direct questions) only when scope, subfield, time window, or target venues are genuinely ambiguous; otherwise state explicit assumptions and proceed.
- **Outputs**: Support dual output — final synthesized report (saved to Artifact Directory Path or `./research/{date}-{mode}-{topic}.md`) plus per-axis/per-paper notes (`./research/{date}-{mode}-{topic}/`) and optional structured JSON/YAML matrices for large surveys.

---

## 4. AI Research Sources, Venues & Retrieval Strategy

The reference repos lack depth across top AI conferences, journals, and open peer-review ecosystems. The skill **must** explicitly cover and prioritize the following sources and retrieval strategies.

### A. Preprints, Open Peer Review & Bibliometric APIs

| Source | Best Used For | Key Access / Retrieval Tactics |
| :--- | :--- | :--- |
| **OpenReview** (`openreview.net`) | ICLR, NeurIPS, ICML, CoRL, TMLR, ARR — **full reviews, meta-reviews, rebuttals, scores, accepted/rejected/withdrawn status** | Search `site:openreview.net` or query OpenReview API v2 (`api2.openreview.net`) / v1 (`api.openreview.net`). Mine reviewer weaknesses and author limitations to identify genuine research gaps. |
| **arXiv** (`arxiv.org`) | Latest preprints across `cs.AI`, `cs.LG`, `cs.CV`, `cs.CL`, `cs.IR`, `cs.NE`, `cs.RO`, `cs.CR`, `stat.ML` | Query `export.arxiv.org/api/query`; check version history (`v1`, `v2+`) and cross-reference whether the paper was later accepted at a peer-reviewed venue. |
| **Semantic Scholar** (`semanticscholar.org`) | Citation counts, influential citations, reference/citing graphs, TLDRs | Use `api.semanticscholar.org` or `site:semanticscholar.org` for snowballing backward (foundational refs) and forward (recent follow-ups). |
| **OpenAlex & DBLP** (`openalex.org`, `dblp.org`) | Clean venue disambiguation, author bibliographies, open-access PDF links | Use `api.openalex.org` and `dblp.org/search/publ/api` to verify exact venue/year and avoid confusing workshop papers with main conference tracks. |
| **Hugging Face Papers & Papers With Code / GitHub** | Trending ML papers, code/weights availability, community benchmarks | Check `huggingface.co/papers` and official GitHub repos for reproducibility, ablation scripts, and reported issues. |
| **Google Scholar** (`scholar.google.com`) | Broad cross-publisher citation discovery | Use selectively (or via `browser` when needed); never attempt to bypass anti-bot/CAPTCHA challenges. |

### B. Top-Tier Conferences & Proceedings

Ensure search modules and venue-filtering instructions explicitly include:

- **Core ML & General AI**:
  - **NeurIPS** (`proceedings.neurips.cc`, OpenReview) — Main track, Datasets & Benchmarks track, Spotlight/Oral papers
  - **ICML** (`proceedings.mlr.press` / PMLR, OpenReview)
  - **ICLR** (OpenReview — including Oral/Spotlight/Poster & rejected/withdrawn for negative-result signals)
  - **AAAI** (`ojs.aaai.org`)
  - **IJCAI** (`ijcai.org/proceedings`)
  - **AISTATS**, **UAI**, **COLT** (PMLR), **ECAI**
- **Computer Vision & Multimodal**:
  - **CVPR**, **ICCV**, **ECCV** (`openaccess.thecvf.com`, `ecva.net`)
  - **WACV**, **BMVC**, **SIGGRAPH** / **SIGGRAPH Asia** (ACM DL)
- **NLP & Computational Linguistics**:
  - **ACL**, **EMNLP**, **NAACL**, **EACL**, **COLING**, **TACL**, **Findings of ACL/EMNLP** (`aclanthology.org` — full open-access proceedings & BibTeX)
- **Data Mining, Web, IR & Databases**:
  - **IEEE ICDM** (IEEE Xplore), **ACM SIGKDD (KDD)**, **TheWebConf (WWW)**, **SIGIR**, **WSDM**, **CIKM** (ACM DL), **SDM** (SIAM), **VLDB**, **ICDE**
- **Robotics, Control, Speech, Agents & Specialized AI**:
  - **ICRA**, **IROS**, **RSS** (`roboticsproceedings.org`), **CoRL** (`proceedings.mlr.press`, OpenReview)
  - **HRI**, **WAFR**, **ISRR**, **Humanoids**, **RoboSoft**, **CASE**, **RO-MAN**, **ICORR**
  - **CDC**, **ACC**, **AAMAS**, **ICASSP**, **Interspeech**
- **Operating Systems, Architecture, Compilers, ML Systems & Mobile/Edge**:
  - *OS & Systems*: **OSDI**, **NSDI**, **FAST**, **HotOS**, **USENIX Security**, **SAIS** (`usenix.org`); **SOSP**, **ATC** *(ACM SIGOPS 2026+)*, **EuroSys**, **SoCC**, **Middleware**, **VEE**, **SYSTOR**, **APSys** (`dl.acm.org`).
  - *Optimization, Compilers & HPC*: **ASPLOS**, **ISCA**, **MICRO**, **HPCA**, **PLDI**, **OOPSLA**, **POPL**, **PPoPP**, **CGO**, **PACT**, **SC**, **HPDC**, **ICS**, **SIGMETRICS**, **MLSys** (`proceedings.mlsys.org`).
  - *Mobile, Ubiquitous & Edge*: **MobiCom**, **MobiSys**, **UbiComp / IMWUT** *(+ **ISWC**)*, **SenSys** *(merged w/ **IPSN** & **IoTDI**)*, **PerCom**, **HotMobile**, **RTSS**, **RTAS**, **EMSOFT**, **SIGCOMM**, **CoNEXT**, **IMC**, **MobiHoc**.

### C. Top-Tier Journals & Transactions

- **IEEE Transactions & Letters**: **IEEE TPAMI**, **IEEE TKDE**, **IEEE TNNLS**, **IEEE TIP**, **IEEE TCSVT**, **IEEE TGRS**, **IEEE T-RO** (Transactions on Robotics), **IEEE RA-L** (Robotics and Automation Letters), **IEEE RAM**, **IEEE/ASME T-MECH**, **IEEE T-ASE**, **IEEE T-CDS**, **IEEE T-IV**, **IEEE T-ITS**, **IEEE TAC**, **IEEE TASLP**, **IEEE TMM**, **IEEE TAI**.
- **Robotics & Interdisciplinary Journals**: **Science Robotics** (AAAS), **IJRR** (SAGE), **RCIM** (Elsevier), **Soft Robotics** (Mary Ann Liebert), **JFR** (Wiley), **Autonomous Robots (AURO)** (Springer), **Robotics and Autonomous Systems (RAS)** (Elsevier), **ACM THRI**, **International Journal of Social Robotics**, **Advanced Intelligent Systems** (Wiley), **JINT** (Springer).
- **ML & AI Core Journals**: **JMLR** (`jmlr.org`), **TMLR** (`openreview.net/group?id=TMLR`), **Artificial Intelligence (AIJ)**, **Machine Learning (MLJ)**, **Nature Machine Intelligence**.
- **Vision, NLP, DM, Systems & Surveys**: **IJCV** (International Journal of Computer Vision), **ACM Computing Surveys (CSUR)** (high-leverage for existing surveys), **ACM IMWUT**, **ACM TOCS**, **IEEE TC**, **IEEE TPDS**, **Computational Linguistics**, **Pattern Recognition**, **Neural Networks**, **Information Fusion**, **ACM TOIS**, **ACM TKDD**.

### D. Venue Verification, Paywall Handling & Source Tiering

1. **Source Quality Hierarchy**:
   - **Tier 1 (Primary — Peer-Reviewed Top Venue)**: Accepted main-track papers at top conferences (e.g., NeurIPS, ICML, ICLR, CVPR, ICCV, ECCV, ACL, EMNLP, AAAI, IJCAI, ICDM, KDD) and top journals (e.g., IEEE TPAMI, JMLR, IJCV, TMLR, ACM CSUR). Note distinctions like *Oral/Spotlight/Best Paper* vs. *Poster/Findings/Workshop*.
   - **Tier 2 (Primary — Preprint / Under Review)**: arXiv preprints, OpenReview active/rejected submissions, official technical reports from established labs. Always label explicitly as `[Preprint]` or `[OpenReview Under Review / Rejected]` — **never** misattribute an arXiv preprint to a conference unless acceptance is verified.
   - **Tier 3 (Secondary / Community)**: Official code repos, benchmark leaderboards, author blog posts, survey summaries. Use for context and implementation signals, not as sole proof of empirical claims.
2. **Paywall & Abstract-Only Guardrail**:
   - For paywalled publishers (IEEE Xplore for TPAMI/ICDM, ACM DL, Springer for IJCV, Elsevier), first search for legal open-access mirrors (author homepage PDFs, arXiv versions, CVF, ACL Anthology, OpenReview, Semantic Scholar/OpenAlex).
   - If only the title/abstract is accessible, mark the reading depth explicitly as `abstract-only` and never extrapolate experimental tables or numbers from memory.

---

## 5. Evidence, Citation & Ideation Quality Rules

1. **Zero Hallucinated Papers or Numbers**: Every paper title, author list, year, venue, metric, and URL must come from tool outputs retrieved during the session.
2. **Expert Technical Depth (No Textbook Padding)**: Assume an ML/CV/robotics researcher audience unless the user asks for an intro. Skip generic definitions (e.g., standard IoU, FPN, kinematics, self-attention) and spend tokens on mechanisms, loss formulations, inductive biases, compute/VRAM/Hz reality, and deployment trade-offs.
3. **Citation Format & Annotated Bibliography**: Include `[FirstAuthor et al. (Year, Venue/Preprint)](url)` plus access date (`YYYY-MM-DD`), confidence (`High` / `Medium` / `Low`), and source tier (`Primary-PeerReviewed` / `Primary-Preprint` / `Secondary`). Conclude comprehensive reviews with a categorized, annotated bibliography of top works.
4. **Benchmark Saturation, Eval Parity & Conflict Surfacing**: Benchmark comparisons, SOTA claims, or field-wide quantitative trends require 2+ independent papers/sources for `High` confidence. Explicitly separate synthetic/simulation scores and vendor claims from real-world/multi-trial reproduced results, audit for benchmark saturation and cross-paper plumbing/split drift (camera views, preprocessing latency, undisclosed HITL, parameter-budget mismatches), and flag conflicting findings with likely methodological causes.
5. **Dense Prose + Mandatory Structured Matrices**: Combine high-signal, scannable prose (distinguishing sourced facts from analytical inference) with structured comparison tables (e.g., *Problem Settings Taxonomy*, *Multi-Tier Stack Comparison*, *Systems & Compute Trade-off Table*) and Gap/Idea cards.
6. **Dual-Pass Verification in Deep Mode**:
   - *Pass 1 (Breadth + Depth)*: Parallel axis search + citation snowballing + OpenReview critique mining.
   - *Pass 2 (Red-Team / Novelty Check)*: Challenge assumptions, look for counter-evidence or negative results, and verify proposed ideas against the latest preprints/proceedings so no "new idea" is already published.

---

## 6. Evaluation & Testing Standards

When developing or updating the skill in this repo, maintain:

- **Adversarial & Benchmark Evals (`evals/`)**: Test traps specific to AI research and validate outputs against `example_prompts/` archetypes (`general_ai.md`, `application_driven.md`, `robotics_cv.md`):
  1. Misattributing an arXiv preprint or rejected OpenReview paper as accepted at NeurIPS/ICLR/CVPR.
  2. Hallucinating metrics/tables behind paywalled IEEE TPAMI / ICDM / ACM papers instead of finding OA mirrors or marking `abstract-only`.
  3. Confusing hype/single-paper claims or synthetic/sim-only scores with multi-cycle trends or real-world performance.
  4. Generating vague/generic "future work" ideas without concrete gap traceability, operational-to-academic framing, or novelty checks against recent literature.
  5. Ignoring conflicting benchmark results, saturation, or cross-paper evaluation/plumbing drift.
- **Deterministic Validation (`tests/`)**: Validate YAML/JSON schemas (if structured extraction is used), verify internal file references from `SKILL.md` to `references/`, `scripts/`, and `assets/`, and check that `SKILL.md` stays concise with progressive disclosure.
