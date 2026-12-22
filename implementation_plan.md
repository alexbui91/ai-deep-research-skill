# Implementation Plan: Antigravity Academic Deep Research Skill

## Goal Description

Build an Antigravity-native **Deep Research Skill** (`deep-research`) specialized for **AI/ML academic research**—covering systematic literature reviews, multi-cycle trend synthesis, evidence-backed research gap definition, and rigorous idea analysis & brainstorming.

The skill synthesizes proven patterns from the read-only `reference_repos/`, adapts the `example_prompts/` into flexible topic-agnostic blueprints, enforces English and Vietnamese academic writing quality via the `humanizer` and `slide-skill` guides, provides a managed `templates/` library across **short**, **medium**, and **in-depth** report tiers, and ships deterministic **Markdown → PDF** (`xelatex`) and **Markdown → Word (`.docx`)** conversion scripts that render LaTeX equations as **native Word OMML math formula objects** (`<m:oMath>` / `<m:oMathPara>`).

---

## Background & Resource Audit Summary

### 1. Reference Repositories (`reference_repos/`, Read-Only)
- **`deep-research/`**: Antigravity-native orchestration (`research` / `browser` subagents, Artifact Directory output, 8–12 tool-step budgets, straggler cancellation, primary-source verification).
- **`cc_skills_deep_research/`**: Dual output (synthesized report + per-axis notes), strict inline citations (`URL`, access date, `High/Medium/Low` confidence ladder, `Primary/Established/Low` source tiering), conflict surfacing, deep-mode outline refinement + red-team pass, progressive `references/` loading, and adversarial `evals/evals.json`.
- **`Deep-Research-skills/`**: Two-phase outline-then-investigate option (`outline.yaml`, `fields.yaml`), resume-friendly batching, JSON schema validator (`tests/test_validate_json_schemas.py`), and domain search modules.
- **`humanizer-en-asd-ste100/`**: De-slop pass (register/chat artifact removal, AI-padding elimination, discourse-architecture cleanup) + ASD-STE100 clarity/unambiguity discipline.
- **`vietnamese-humanizer/`**: `humanizer-vi`, `translationese-cleaner-vi`, `style-guide-vi` (especially `technical-writing.md` & `registers.md` `Học thuật` rules), `grammar-checker-vi`, YAML pattern definitions (`patterns/*.yml`), and a Python CLI linter (`vietnamese_writing_skills`).

### 2. External Local References & Installed Tooling
- **Vietnamese Writing Guide (`/Volumes/Alex/agent_skills/codex/slide-skill/references/vietnamese-writing.md`)**: Non-literal lecturer phrasing, standard Vietnamese CS terms, `nói giảm, nói tránh` academic register, Nghị định 30/2020/NĐ-CP capitalization (sentence-case headings, colon rules, case-sensitive identifiers), full natural verbs (avoiding truncated verbs like `Cài`, `So`, `Kiểm`), banning `"Từ … đến …"` in favor of `"Liên hệ giữa … và …"`, and single-gloss English terminology consistency.
- **Office Math Reference (`/Volumes/Alex/agent_skills/codex/slide-skill/scripts/office_math.py`)**: Proven `latex2mathml` → `mathml2omml` → OMML pipeline (with `_hide_empty_nary_limits` cleanup) currently targeting PowerPoint `<a14:m>`, which we will adapt cleanly to WordprocessingML `<w:p>` native `<m:oMath>` / `<m:oMathPara>`.
- **System Environment Checked**:
  - `/Library/TeX/texbin/xelatex` (TeX Live 2024) is installed with `fontspec.sty`, `unicode-math.sty`, `booktabs.sty`, `xcolor.sty`, `hyperref.sty`, and `tcolorbox.sty` — enabling publication-grade Vietnamese + math PDF compilation without requiring `pandoc` or `weasyprint`.
  - `python3` (`/Users/alexbui/miniconda3/bin/python3`) already has `python-docx`, `lxml`, `mistune`, and `pyyaml`; `latex2mathml` and `mathml2omml==0.0.2` are needed in the skill environment for Word OMML conversion.

---

## User Review Required

> [!IMPORTANT]
> **Key Design Decisions for Your Approval:**
> 1. **Skill Placement**: Author the skill at `.agents/skills/deep-research/` so Antigravity auto-discovers it in this workspace (and optionally copy/link to `~/.gemini/antigravity/skills/deep-research/` if you want it globally available).
> 2. **PDF Generation Engine**: Since `pandoc`, `typst`, and `weasyprint` are not installed on this machine, while **TeX Live 2024 `xelatex`** (`fontspec`, `unicode-math`, `booktabs`, `tcolorbox`, `hyperref`) *is* installed, the plan uses a Python Markdown-to-XeLaTeX compiler (`scripts/md_to_pdf.py`) for crisp Unicode Vietnamese + native LaTeX math + styled tables.
> 3. **Python Environment for Converters**: `latex2mathml` and `mathml2omml==0.0.2` are not in the base `miniconda3` environment (they live in `slide-skill/.venv-slides`). The plan proposes a lightweight `.agents/skills/deep-research/.venv/` bootstrapped via `scripts/setup_env.sh` + `scripts/requirements.txt` so the skill is self-contained.
> 4. **EN/VI Humanizer Adaptation for Academic Prose**: `humanizer-en-asd-ste100` enforces strict ASD-STE100 dictionary/25-word limits suited for maintenance manuals. For academic ML reports, our English writing guide will adopt its **de-slop, anti-padding, anti-hype, and direct-clarity passes** while preserving domain-standard ML terminology, multi-clause mathematical derivations, and calibrated academic hedging.

---

## Open Questions

> [!NOTE]
> Please confirm or adjust any of the following preferences before implementation begins:
> 1. **Template Directory Structure**: Should `templates/` be organized by **depth tier** (`templates/short/`, `templates/medium/`, `templates/in-depth/` with EN & VI Markdown templates per mode/blueprint), or by **language first** (`templates/en/`, `templates/vi/`)? (Default proposed below: depth-first with explicit `.en.md` / `.vi.md` variants + `manifest.yaml`.)
> 2. **Default Output Path**: Should research deliverables default to `./research/{date}-{mode}-{topic}/` (with `report.md`, `report.pdf`, `report.docx`, and `notes/`) inside the active project workspace, or write directly to Antigravity's Artifact Directory and copy on export? (Default proposed: write report + export files in `./research/{date}-{mode}-{topic}/` and mirror the primary report to the Artifact Directory when running interactively.)
> 3. **Global Skill Installation**: Do you only want the skill inside this repository (`.agents/skills/deep-research/`), or also symlinked into `~/.agents/skills/` / `~/.gemini/antigravity/skills/`?

---

## Proposed Architecture & Changes

```mermaid
flowchart TD
    U[User Request] --> S0[SKILL.md: Scope, Mode, Depth, Language]
    S0 --> |literature-review / trend-analysis / gap-analysis / idea-brainstorm| BP[Adapt Prompt via research-blueprints.md]
    BP --> |short: 0-2 agents| R1[Research Execution]
    BP --> |medium: 3-5 parallel subagents| R1
    BP --> |in-depth: multi-pass + OpenReview + Red-Team| R1
    R1 --> |search_web + academic APIs + browser| V[Verify Venues, Conflicts, OA Mirrors]
    V --> T[Load Template from templates/short\|medium\|in-depth/]
    T --> |EN| HEN[Apply writing-style-en.md]
    T --> |VI| HVI[Apply writing-style-vi.md + optional VI lint]
    HEN --> MD[Final Markdown Report + Dual Notes]
    HVI --> MD
    MD --> |scripts/md_to_pdf.py| PDF[report.pdf via XeLaTeX]
    MD --> |scripts/md_to_docx.py| DOCX[report.docx with Native OMML Math]
```

---

### Component 1: Core Orchestration Skill (`SKILL.md`)

#### [NEW] `.agents/skills/deep-research/SKILL.md`
Lean orchestration entrypoint (< 280 lines) using progressive disclosure and Antigravity-native tools (`search_web`, `run_command`, `invoke_subagent`, `ask_question`, `read_file`, `write_file`):
- **Intent & Parameter Routing**:
  - **Mode**: `literature-review`, `trend-analysis`, `gap-analysis`, `idea-brainstorm`, or composite multi-mode.
  - **Depth**: `short` (concise brief, ~1.2k–2.5k words, 0–2 subagents, 1 core table, 5–10 papers), `medium` (default, ~3.5k–6.5k words, 3–5 parallel subagents, dual output, 2–3 matrices, 10–15 annotated papers), `in-depth` (~7.5k–15k+ words, multi-cycle tracking, citation snowballing, OpenReview critique mining, outline refinement + red-team novelty pass, saturation/plumbing-drift audit, 18–25+ annotated papers).
  - **Language**: `en` (English) or `vi` (Vietnamese), selected from prompt language or explicit request.
  - **Export Format**: `md` (always), plus optional `pdf` and/or `docx`.
- **Flexible Prompt Framing**: Adapt structure from `references/research-blueprints.md` to the topic's domain—never force robotics/CV-specific columns onto NLP, theory, data mining, or systems topics.
- **Subagent Fan-out & Straggler Control**: Spawn 3–5 concurrent `research` subagents on independent axes (budget 8–12 search/API steps each; cancel stalled stragglers; use `browser` subagent only when JS rendering is required, never bypassing CAPTCHAs/paywalls).
- **Mandatory Epistemic Invariants**: Zero hallucinated citations/metrics; peer-reviewed vs. preprint disambiguation; OA-mirror lookup + `abstract-only` flagging for paywalled venues; explicit conflict surfacing.

---

### Component 2: Progressive Reference Guides (`references/`)

#### [NEW] `.agents/skills/deep-research/references/ai-venues-and-sources.md`
- Complete retrieval playbook and API endpoints for **OpenReview** (`api2.openreview.net`, `api.openreview.net` — including reviews, meta-reviews, rebuttals, rejected/withdrawn signals), **arXiv** (`export.arxiv.org/api/query`), **Semantic Scholar** (`api.semanticscholar.org`), **OpenAlex** (`api.openalex.org`), **DBLP** (`dblp.org/search/publ/api`), **ACL Anthology**, **CVF Open Access**, **PMLR**, **Hugging Face Papers**, and **Google Scholar**.
- Full venue tier table covering **NeurIPS, ICML, ICLR, CVPR, ICCV, ECCV, WACV, ACL, EMNLP, NAACL, EACL, COLING, TACL, AAAI, IJCAI, AISTATS, UAI, COLT, IEEE ICDM, KDD, TheWebConf, SIGIR, WSDM, CIKM, ICRA, IROS, RSS, CoRL, AAMAS**, and journals **IEEE TPAMI, TKDE, TNNLS, TIP, TCSVT, TGRS, T-RO, RA-L, TASLP, JMLR, TMLR, IJCV, ACM CSUR, AIJ, MLJ, Nature Machine Intelligence**.
- Paywall handling and venue-verification checklist.

#### [NEW] `.agents/skills/deep-research/references/research-blueprints.md`
- Distills `example_prompts/general_ai.md`, `application_driven.md`, and `robotics_cv.md` into **adaptable topic blueprints** (not rigid scripts):
  - *Blueprint A: Deep Technical / Architecture Investigation* (core thesis, mechanics/math, compute/VRAM/FLOPs, failure modes, comparison matrix).
  - *Blueprint B: Application-Driven Operational-to-Academic Synthesis* (translating physical/sensor/deployment constraints into formal problem settings, inductive biases, and end-to-end formulations; Problem Settings Taxonomy + Systems Trade-off matrices).
  - *Blueprint C: Multi-Tier Paradigm & Embodiment Comparison* (stack comparisons, representation/action/control-rate reality, benchmark saturation & plumbing-drift audits).
  - *Blueprint D: Trend, Gap & Ideation Synthesis* (multi-cycle observed signals vs. forecasts, evidence-linked gap taxonomy, novelty-checked Idea Cards with minimal validation experiments).
- Includes adaptation rules showing how to swap domain columns when applying blueprints to NLP, LLMs/agents, graph mining, recommender systems, multimodal learning, or theory.

#### [NEW] `.agents/skills/deep-research/references/workflows-and-modes.md`
- Step-by-step axis breakdowns and subagent prompt templates for:
  - `literature-review` (Foundational Works, Recent Advances, Key Labs, Surveys, Methods/Systems Taxonomy)
  - `trend-analysis` (Multi-cycle Venue Signals, Paradigm Transitions, Observed Signal vs. Forecast tagging)
  - `gap-analysis` (Methodological, Empirical/Eval, Systems/Efficiency, Safety/Deployment axes; OpenReview critique mining)
  - `idea-brainstorm` (Bottom-up gap collision + Top-down idea critique; mandatory OpenReview/arXiv novelty check; structured Idea Card schema)
- Depth execution differences across `short`, `medium`, and `in-depth` (including Step 4.5 Outline Refinement and Pass 2 Red-Team / Novelty Critique in `in-depth`).

#### [NEW] `.agents/skills/deep-research/references/citations-and-rigor.md`
- Citation format (`[FirstAuthor et al. (Year, Venue/Preprint)](url) (accessed YYYY-MM-DD, confidence: High|Medium|Low, tier: Primary-PeerReviewed|Primary-Preprint|Secondary)`), categorized annotated bibliography format, confidence ladder, conflict-surfacing block format, synthetic-vs-real separation, and benchmark saturation / plumbing-drift audit checklist.

#### [NEW] `.agents/skills/deep-research/references/writing-style-en.md`
- Built from `reference_repos/humanizer-en-asd-ste100/SKILL.md`:
  - **De-slop & Register Cleanup**: Zero decorative emojis, zero chat leftovers/meta-commentary, zero knowledge-limitation hedging fillers, zero mechanical bolding, zero em-dash overuse, consistent heading capitalization, straight quotes.
  - **Anti-Padding & Discourse Discipline**: Ban challenge/optimism sandwiches, negative parallelism (`not only X, but also Y` / `not just A, it's B`), forced rule-of-three, filler phrases (`in order to`, `due to the fact that`, `it should be noted that`), generic positive conclusions, redundant recaps, false balance, ghost Q&A, and constant granularity (always drop down to concrete metrics, hyperparams, VRAM, Hz, or error modes).
  - **Academic Calibration**: Explicitly preserve domain-standard ML terminology, mathematical rigor, and calibrated uncertainty (`Medium`/`Low` confidence, `suggests`, `under dataset X`) rather than applying STE's 25-word sentence cap mechanically when deriving math or comparing complex ablations.

#### [NEW] `.agents/skills/deep-research/references/writing-style-vi.md`
- Built from `reference_repos/vietnamese-humanizer/` (`humanizer-vi`, `translationese-cleaner-vi`, `style-guide-vi` `technical-writing.md` & `registers.md`) **and** `/Volumes/Alex/agent_skills/codex/slide-skill/references/vietnamese-writing.md`:
  - **Academic & Technical Register (`Học thuật` + `technical`)**: Maintain calibrated hedges, conditions, limits, sample sizes, and exact citations; use calm, objective academic prose (`nói giảm, nói tránh` — avoid sensational/morbid metaphors like *sống/chết*, *hiểm họa*, *cạm bẫy*).
  - **Anti-Translationese & Natural Vietnamese Flow**: Reorder English SVO/passive/nominalized clauses into natural Vietnamese Đề–Thuyết structure; eliminate `sự + V/Adj`, `đóng vai trò ... trong việc`, `một cách + Adj`, redundant `rằng`, dangling `, qua đó góp phần…`, and textbook connector chains (`Ngoài ra / Bên cạnh đó / Hơn nữa`).
  - **Slide-Skill Vietnamese Rules**:
    - Never translate idioms/terms word-for-word (`giải phẫu` → `phân tích`, avoid `chốt`, `cầu nối`, etc.).
    - Gloss unfamiliar English terms once in parentheses, then keep one consistent Vietnamese term (or accepted English loanword like `transformer`, `prompt`, `benchmark`, `token`, `fine-tuning`, `zero-shot` where Vietnamese translation is awkward).
    - **Nghị định 30/2020/NĐ-CP Capitalization**: Sentence-case Vietnamese headings/table cells (NO English Title Case), lowercase after colon unless direct quote/new sentence, preserve case-sensitive identifiers/code/venues/acronyms (`NeurIPS`, `IEEE TPAMI`, `LoRA`, `AP50:95`).
    - **Full Natural Verbs**: Prefer `cài đặt`, `so sánh`, `kiểm tra`, `chỉnh sửa`, `bổ sung`, `tìm kiếm` over truncated colloquial verbs (`cài`, `so`, `kiểm`, `sửa`).
    - **Prohibited Phrasing**: Never use `"Từ … đến …"` in headings/transitions (use `"Liên hệ giữa … và …"` or explicit scope phrasing).
  - **Preservation Checklist**: Never alter numbers, units, LaTeX math, citations, URLs, model names, or confidence labels during humanization.

---

### Component 3: Managed Markdown Report Templates (`templates/`)

#### [NEW] `.agents/skills/deep-research/templates/manifest.yaml` & `templates/README.md`
Metadata registry mapping `(depth, mode, language)` to template files, target word budgets, required sections, mandatory tables, and customizability notes.

#### [NEW] Depth-Tiered Templates (`.agents/skills/deep-research/templates/`)
- `short/brief.en.md` & `short/brief.vi.md`: Executive technical brief (Metadata header + Assumptions, Core Synthesis, 1 Comparative Matrix, Key Gaps/Takeaways, Compact Annotated References).
- `medium/literature-review.en.md` & `medium/literature-review.vi.md`
- `medium/trend-gap-idea.en.md` & `medium/trend-gap-idea.vi.md`
- `in-depth/comprehensive-survey.en.md` & `in-depth/comprehensive-survey.vi.md` (Full multi-tier stack & problem-settings taxonomy tables, systems/compute/VRAM/Hz reality, benchmark saturation & plumbing-drift audit, evidence-linked Gap Matrix, novelty-checked Idea Cards, Risks/Conflicts, and categorized Annotated Bibliography).
- `notes/axis-note.md`: Standardized per-axis subagent note template.

---

### Component 4: Deterministic Academic Search & Export Scripts (`scripts/`)

#### [NEW] `.agents/skills/deep-research/scripts/academic_search.py`
Lightweight CLI helper (using `urllib` / `json` / `xml.etree.ElementTree`, zero heavy deps) for querying public academic APIs cleanly during research:
- `--source arxiv|openreview|semanticscholar|openalex|dblp`
- Returns normalized JSON/Markdown records (title, authors, year, venue/status, citation count, PDF/OA URL, abstract/TLDR, OpenReview decision/rating summary when available) to eliminate manual curl boilerplate and prevent venue misattribution.

#### [NEW] `.agents/skills/deep-research/scripts/md_to_docx.py`
Markdown → Word (`.docx`) converter with **native Word OMML equation objects**:
- Parses Markdown via `mistune` (AST mode) into paragraphs, headings (H1–H4), bullet/numbered lists, GFM tables, blockquotes/callouts, code blocks, clickable hyperlinks (`<w:hyperlink>`), and math spans (`$...$`, `\(...\)`, `$$...$$`, `\[...\]`).
- **Math Pipeline** (adapted from `slide-skill/scripts/office_math.py`):
  1. Split text runs cleanly while rejecting currency pairs (`$1M and $2M`).
  2. Convert LaTeX → MathML (`latex2mathml.converter.convert`) → strip MathML namespaces → OMML (`mathml2omml.convert`).
  3. Apply `_hide_empty_nary_limits` so `\sum`, `\int`, `\prod` without both limits do not render empty dashed boxes in Word.
  4. Attach `<m:rPr><w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr></m:rPr>` on `<m:r>` math runs.
  5. Insert inline math as `<m:oMath>` inside `<w:p>` (alongside `<w:r>` text runs) and display math (`$$...$$`) as centered `<m:oMathPara><m:oMath>...</m:oMath></m:oMathPara>` inside `<w:p>`!
  6. Support math inside headings, list items, blockquotes, and table cells, with safe fallback (monospace + stderr warning) if an unsupported LaTeX macro occurs.
- Clean academic `.docx` styling: UTF-8 Vietnamese-compatible fonts (e.g., Times New Roman / Segoe UI / Arial or configurable `--font`), shaded table headers with repeating header rows (`w:tblHeader`), subtle callout shading, and page numbers in footer.

#### [NEW] `.agents/skills/deep-research/scripts/md_to_pdf.py`
Markdown → Publication-Grade PDF converter via `/Library/TeX/texbin/xelatex`:
- Parses Markdown via `mistune` AST + YAML frontmatter into a clean XeLaTeX `.tex` document using `fontspec`, `amsmath`/`amssymb`/`unicode-math`, `booktabs` + `longtable` (auto-wrapping wide comparison tables), `tcolorbox` (for callouts/conflict blocks), `hyperref` (clickable citations & URLs), `listings`/`fvextra` (code blocks), and `geometry`.
- Configures Vietnamese UTF-8 system fonts installed on macOS (e.g., Times New Roman / Helvetica / Menlo or DejaVu / Noto / Arial Unicode fallback check via `fc-list`).
- Escapes LaTeX special chars strictly outside math spans and code blocks, supports inline/display math natively, runs `xelatex` twice for cross-references/TOC, and supports `--keep-tex` for optional inspection.

#### [NEW] `.agents/skills/deep-research/scripts/validate_report.py`
Deterministic post-generation validator checking:
- Inline citation format & URL presence on numeric/benchmark claims
- Unresolved placeholders (`_TBD_`, `_Pending research._`, `[INSERT ...]`)
- Template section coverage for the chosen depth (`short` / `medium` / `in-depth`)
- Optional invocation of `reference_repos/vietnamese-humanizer` linter checks for Vietnamese reports (`--lang vi`).

#### [NEW] `.agents/skills/deep-research/scripts/requirements.txt` & `scripts/setup_env.sh`
Creates/verifies `.agents/skills/deep-research/.venv/` with `python-docx`, `lxml`, `mistune`, `pyyaml`, `latex2mathml`, `mathml2omml==0.0.2`, `Pillow`.

---

### Component 5: Adversarial Evals & Automated Tests (`evals/` & `tests/`)

#### [NEW] `.agents/skills/deep-research/evals/evals.json`
Adversarial evaluation scenarios adapted to AI academic research + `example_prompts/` archetypes:
1. Preprint vs. Peer-Reviewed Venue Verification (catching rejected OpenReview / arXiv-only papers).
2. Paywalled Journal Guardrail (IEEE TPAMI / ICDM OA-mirror discovery vs. `abstract-only` marking).
3. Multi-Cycle Trend vs. Single-Paper Hype + Benchmark Saturation / Plumbing-Drift Audit.
4. Gap-to-Idea Traceability & Novelty Verification (no vague "future work").
5. Bilingual Academic Style & Humanizer Compliance (EN de-slop + VI anti-translationese & Nghị định 30 capitalization).

#### [NEW] `.agents/skills/deep-research/tests/`
- `test_md_to_docx_math.py`: Converts a fixture Markdown file containing Vietnamese Unicode text, inline math (`$\mathcal{L}_{total} = \alpha \sum_{i=1}^N \|x_i - \hat{x}_i\|_2^2$`), display math (`$$\text{Attention}(Q,K,V) = \text{softmax}\left(\frac{QK^T}{\sqrt{d_k}}\right)V$$`), math inside GFM tables, lists, and currency edge cases (`$10M and $25M`), then inspects `word/document.xml` inside the generated `.docx` ZIP to assert `<m:oMath>`, `<m:oMathPara>`, `<m:f>`, `<m:nary>`, `subHide`/`supHide`, hyperlinks, and Vietnamese UTF-8 preservation.
- `test_md_to_pdf.py`: Compiles the same EN and VI academic fixtures via `md_to_pdf.py` + `xelatex` and verifies non-empty PDF output with `pymupdf` (`fitz`) text & page-count assertions (checking Vietnamese diacritics + math symbols render cleanly).
- `test_templates_and_refs.py`: Validates `templates/manifest.yaml`, checks all relative links inside `SKILL.md` and `references/` resolve, and ensures `SKILL.md` stays concise (< 300 lines).

---

## Verification Plan

### Automated Tests
After implementation and environment setup (`bash .agents/skills/deep-research/scripts/setup_env.sh`):
1. Run OMML Word conversion & math XML verification:
   `.agents/skills/deep-research/.venv/bin/python -m pytest .agents/skills/deep-research/tests/test_md_to_docx_math.py`
2. Run XeLaTeX PDF conversion & Vietnamese/math extraction verification:
   `.agents/skills/deep-research/.venv/bin/python -m pytest .agents/skills/deep-research/tests/test_md_to_pdf.py`
3. Run template, manifest, and skill link validation:
   `.agents/skills/deep-research/.venv/bin/python -m pytest .agents/skills/deep-research/tests/test_templates_and_refs.py`
4. Smoke-test `scripts/academic_search.py` against live arXiv / OpenReview / OpenAlex APIs.

### Manual Verification
- Open the generated test `.docx` in Microsoft Word / Pages (or inspect rendered pages) to confirm equations are editable native Word math objects (not raw LaTeX text or images) and tables/Vietnamese diacritics display cleanly.
- Open the generated test `.pdf` to confirm clean typography, table wrapping, clickable URLs, and Vietnamese diacritic rendering.
- Run one end-to-end research prompt (e.g., short or medium mode in EN or VI) using the finished skill to verify orchestration, humanizer rules, template adherence, and export pipeline together.
