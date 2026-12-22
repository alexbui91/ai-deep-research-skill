---
name: deep-research
description: >-
  Conduct rigorous AI/ML academic deep research across literature reviews, field
  trend synthesis, evidence-backed research gap definition, and idea
  analysis/brainstorming. Produces English or Vietnamese reports in short,
  medium, or in-depth tiers from managed Markdown templates, with deterministic
  exports to PDF (XeLaTeX) and Word (.docx with native OMML equations). Use for
  surveys, multi-cycle venue analyses, gap discovery, or research ideation; do
  not use for simple single-fact lookups.
---

# Academic Deep Research

Act as a Principal AI Research Scientist orchestrating parallel evidence gathering, primary-source verification, and rigorous technical synthesis.

## 1. Parameters & Routing

Determine four parameters from the user prompt (ask via `ask_question` **only** if the topic or goal is genuinely ambiguous; otherwise state explicit assumptions in the report header and proceed):

1. **Mode** (one or composite):
   - `literature-review` — foundational works, recent advances (1–3 cycles), taxonomy, systems/compute reality, annotated bibliography.
   - `trend-analysis` — multi-cycle trajectories across top venues, rising vs. plateauing paradigms, observed signals vs. forecasts.
   - `gap-analysis` — evidence-backed taxonomy of open problems (methodological, eval/empirical, systems, safety/deployment) + OpenReview critique mining.
   - `idea-brainstorm` — bottom-up ideation from verified gaps or top-down critique of a user's proposed idea, with mandatory arXiv/OpenReview novelty checks and validation plans.
2. **Depth**:
   - `short` — ~1,200–2,500 words | 0–2 subagents | 1 core comparison table | 5–10 key papers | single-pass verification.
   - `medium` *(default)* — ~3,500–6,500 words | 3–5 parallel subagents | dual output (report + axis notes) | 2–3 structured matrices | 10–15 annotated papers.
   - `in-depth` — ~7,500–15,000+ words | multi-phase fan-out + citation snowballing + OpenReview critique mining | outline refinement + red-team/novelty pass | benchmark saturation & plumbing-drift audit | 18–25+ annotated papers.
3. **Language**: `en` (English, default unless prompted in Vietnamese or requested) or `vi` (Vietnamese).
4. **Export**: `md` (always), plus `pdf` and/or `docx` when requested.

## 2. Reference Loading (Progressive Disclosure)

Load only the references needed for the current step:

| File | When to Load |
| :--- | :--- |
| [ai-venues-and-sources.md](./references/ai-venues-and-sources.md) | Before searching venues, APIs, or verifying acceptance |
| [research-blueprints.md](./references/research-blueprints.md) | During scoping, to adapt structure to the user's specific domain |
| [workflows-and-modes.md](./references/workflows-and-modes.md) | Before launching subagents or running `in-depth` Pass 2 |
| [citations-and-rigor.md](./references/citations-and-rigor.md) | Before writing notes or synthesizing claims & benchmarks |
| [visual-figures-and-critique.md](./references/visual-figures-and-critique.md) | When sourcing/verifying paper figures, writing per-tier/setting critiques, or exporting via Chrome HTML→PDF |
| [writing-style-en.md](./references/writing-style-en.md) | When drafting or editing an English (`en`) report |
| [writing-style-vi.md](./references/writing-style-vi.md) | When drafting or editing a Vietnamese (`vi`) report |

## 3. Execution Workflow

1. **Orient & Adapt Scope**:
   - Check today's date (`date +%Y-%m-%d`) and check `./research/` for prior reports on the topic.
   - Select the best-fitting blueprint from [research-blueprints.md](./references/research-blueprints.md) and adapt headings, table columns, and venue filters to the user's exact topic (never copy domain-specific columns blindly across subfields).
   - Select the matching template from [templates/manifest.yaml](./templates/manifest.yaml) and initialize `./research/{date}-{mode}-{slug}/report.md` (plus `notes/` in `medium` / `in-depth`).
2. **Gather in Parallel**:
   - For `medium` / `in-depth`, spawn 3–5 concurrent `research` subagents via `invoke_subagent` (cap at 2–3 on slow models; use `browser` subagent only when JS rendering is required, never bypassing CAPTCHAs/paywalls).
   - Give each subagent a self-contained prompt from [workflows-and-modes.md](./references/workflows-and-modes.md), an 8–12 tool-step budget, and instructions to query [academic_search.py](./scripts/academic_search.py) (`arxiv`, `openreview`, `semanticscholar`, `openalex`, `dblp`) alongside `search_web`.
   - Write each subagent's findings to `./research/{date}-{mode}-{slug}/notes/{axis}.md` immediately on arrival; cancel stalled stragglers rather than blocking indefinitely.
3. **Verify & Deep-Pass (`in-depth` only)**:
   - Re-check outline coverage against retrieved evidence; run targeted gap-fill queries where sections are thin.
   - Run a red-team / novelty check: verify proposed ideas against the latest arXiv preprints and OpenReview submissions, audit benchmark saturation & cross-paper plumbing drift, and surface conflicting results.
4. **Synthesize, Visualize & Humanize**:
   - Write for an expert ML researcher audience (skip textbook definitions; prioritize mechanisms, math, inductive biases, compute/VRAM/Hz reality, and deployment trade-offs).
   - For `medium` / `in-depth` reports (or when visual expansion is requested), follow [visual-figures-and-critique.md](./references/visual-figures-and-critique.md) to extract and visually verify authentic paper figures (arXiv HTML first, high-DPI PDF crop fallback) covering each paradigm tier, each problem setting, and core architectural/mathematical methods—and open each tier and problem setting with a **brief 1–2 sentence introduction** (*"what is this tier/setting?"*) before the 5-part critique (`Difficulty`, `Existing Problems`, `Research Gap`, `Approach of Current Methods [Partial Coverage]`, `Promising Extensions & Improvements`).
   - Apply [writing-style-en.md](./references/writing-style-en.md) (`en`) or [writing-style-vi.md](./references/writing-style-vi.md) (`vi`) in a single careful pass while preserving every number, LaTeX formula, URL, and citation.
   - Strip all inline parenthetical metadata tags such as `(accessed 2026-12-18, confidence: High, tier: Primary-PeerReviewed)` (and `reading_depth: ...`) from report paragraphs; keep clean `[FirstAuthor et al. (Year, Venue/Preprint)](url)` links in prose. Retain access date, confidence, and tier metadata in `notes/*.md`, the annotated bibliography, and dedicated audit callouts.
   - Validate with [validate_report.py](./scripts/validate_report.py).
5. **Deliver & Export**:
   - Mirror the final report to the session Artifact Directory when running interactively (keep chat response to a short pointer + key findings/decisions).
   - When PDF or Word export is requested, run [md_to_pdf.py](./scripts/md_to_pdf.py) and/or [md_to_docx.py](./scripts/md_to_docx.py) using `<skill_dir>/.venv/bin/python` (relative to this `SKILL.md` directory; bootstrap via [setup_env.sh](./scripts/setup_env.sh) if missing). If `xelatex` is unavailable or you need clickable PDF Tables of Contents, sidebar bookmarks, and embedded local figures, run [md_to_pdf_chrome.py](./scripts/md_to_pdf_chrome.py) (documented in [visual-figures-and-critique.md](./references/visual-figures-and-critique.md)).

## 4. Non-Negotiable Epistemic Rules

- **Zero hallucinated papers, authors, venues, metrics, or URLs.** Every claim and number must trace to tool outputs retrieved in the session.
- **Verify venue status:** Never label an arXiv preprint or rejected/under-review OpenReview paper as accepted at NeurIPS/ICLR/CVPR unless verified in proceedings or official OpenReview decisions.
- **Paywall guardrail:** Search legal open-access mirrors first (arXiv, OpenReview, CVF, ACL Anthology, PMLR, author PDFs); if only the abstract is accessible, mark `abstract-only` and never extrapolate table numbers.
- **Separate evidence tiers:** Distinguish peer-reviewed real-world results from simulation-only scores, synthetic benchmarks, or unverified vendor claims.
