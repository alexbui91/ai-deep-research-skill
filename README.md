# AI Deep Research Skill (Antigravity)

An Antigravity-native **Deep Research Skill** specialized for **AI/ML academic research**: systematic literature reviews, multi-cycle trend synthesis, evidence-backed research gap definition, and novelty-checked idea brainstorming.

## Features

- **Four core research modes**: `literature-review`, `trend-analysis`, `gap-analysis`, and `idea-brainstorm` (plus composite multi-mode runs).
- **Three report depth tiers**: `short`, `medium`, and `in-depth` with managed Markdown templates in **English (`en`)** and **Vietnamese (`vi`)**.
- **Comprehensive venue & source playbook**: Covers OpenReview (reviews, meta-reviews, rebuttals, accept/reject/withdraw signals), arXiv, Semantic Scholar, OpenAlex, DBLP, ACL Anthology, CVF, PMLR, USENIX, MLSys, top AI/ML/CV/NLP/Data Mining/Robotics/OS/Systems/Mobile conferences, and Q1 journals.
- **Visual figures & critique workflow**: Reference guidelines for extracting/verifying paper figures and writing structured 5-part critiques per paradigm tier and problem setting.
- **Bilingual humanizer & writing rigor**: Dedicated English (anti-slop, calibrated academic clarity) and Vietnamese (anti-translationese, academic register, Nghị định 30/2020/NĐ-CP capitalization) guides.
- **Deterministic exporters**:
  - **PDF (XeLaTeX)**: `scripts/md_to_pdf.py` (Unicode Vietnamese + LaTeX math + wrapping tables).
  - **PDF (Chrome HTML→PDF)**: `scripts/md_to_pdf_chrome.py` (clickable TOC, bookmarks, and embedded figures).
  - **Word (`.docx`)**: `scripts/md_to_docx.py` (converts LaTeX math to native editable Word OMML `<m:oMath>` / `<m:oMathPara>` objects).
- **Verification & evals**: `scripts/validate_report.py`, adversarial `evals/evals.json`, and `pytest` unit/regression tests.

## Repository Structure

```text
.
├── .agents/skills/deep-research/
│   ├── SKILL.md                  # Orchestration entrypoint (/deep-research)
│   ├── references/               # Venues, blueprints, workflows, rigor, visuals, EN/VI style guides
│   ├── templates/                # Managed Markdown templates (short / medium / in-depth / notes)
│   ├── scripts/                  # API search, report validator, PDF & Word/OMML exporters
│   ├── evals/                    # Adversarial AI-research evaluations
│   └── tests/                    # Automated pytest suite
├── example_prompts/              # Canonical benchmark prompt archetypes
├── GEMINI.md                     # Repository development guide
└── implementation_plan.md        # Architecture & implementation plan
```

## Installation

### Automatic Installer (Recommended)
Run `install.sh` from the repository root to install globally (`~/.gemini/config/skills/deep-research`) and bootstrap the Python `.venv` automatically:

```bash
chmod +x install.sh
./install.sh
```

Common options:
```bash
# Install into a specific project workspace (.agents/skills/deep-research)
./install.sh --workspace /path/to/your/project

# Install into a custom skills folder
./install.sh --target /Volumes/Alex/agent_skills/antigravity

# Symlink instead of copying (for active skill development) + run tests
./install.sh --link --verify
```

### Manual Installation
1. **Workspace-scoped (auto-discovered as `/deep-research`):**
   Copy `.agents/skills/deep-research/` into your project's `.agents/skills/` folder.
2. **Global across workspaces:**
   Copy or symlink `.agents/skills/deep-research/` to `~/.gemini/config/skills/deep-research` (or register its parent path in `~/.gemini/config/skills.json`).
3. **Set up Python converter environment:**
   ```bash
   bash .agents/skills/deep-research/scripts/setup_env.sh
   ```

## Usage

### In Antigravity Chat
```text
/deep-research (medium, en, export pdf and docx) literature review on test-time compute scaling (2024–2026)
```
```text
/deep-research (in-depth, vi, xuất pdf và docx) tổng hợp xu hướng và khoảng trống nghiên cứu về nén KV-cache (2024–2026)
```

### Standalone Scripts
Use the skill's `.venv` Python (`.agents/skills/deep-research/.venv/bin/python`):

```bash
# Search academic APIs (arxiv | openreview | semanticscholar | openalex | dblp)
.agents/skills/deep-research/.venv/bin/python .agents/skills/deep-research/scripts/academic_search.py \
  --source openreview --query "KV cache compression" --limit 5

# Validate a report
.agents/skills/deep-research/.venv/bin/python .agents/skills/deep-research/scripts/validate_report.py \
  report.md --template-id medium-lit-en --lang en

# Export Markdown to Word (.docx with native OMML equations)
.agents/skills/deep-research/.venv/bin/python .agents/skills/deep-research/scripts/md_to_docx.py \
  report.md -o report.docx

# Export Markdown to PDF (XeLaTeX or Chrome)
.agents/skills/deep-research/.venv/bin/python .agents/skills/deep-research/scripts/md_to_pdf.py \
  report.md -o report.pdf
.agents/skills/deep-research/.venv/bin/python .agents/skills/deep-research/scripts/md_to_pdf_chrome.py \
  report.md -o report.pdf
```

## Customizing Report Templates & Prompts

### 1. Updating or Adding Report Templates

Templates live in `.agents/skills/deep-research/templates/` (`short/`, `medium/`, `in-depth/`, and `notes/`) and are registered in `templates/manifest.yaml`.

- **Modify an existing template:**
  1. Edit the Markdown file (for example, `.agents/skills/deep-research/templates/medium/literature-review.en.md` or `in-depth/comprehensive-survey.vi.md`).
  2. Keep YAML frontmatter, standard GFM tables, and `$...$` / `$$...$$` LaTeX delimiters so `md_to_docx.py`, `md_to_pdf.py`, and `md_to_pdf_chrome.py` continue to export cleanly.
  3. If you rename, add, or remove any top-level `##` section heading, update `required_headings` for that template entry in `.agents/skills/deep-research/templates/manifest.yaml` so `validate_report.py` and `pytest` stay in sync.
  4. For Vietnamese (`.vi.md`) templates, keep sentence-case headings (no English Title Case), full natural verbs, and avoid `"Từ … đến …"` in headings (see `references/writing-style-vi.md`).

- **Add a new template:**
  1. Create a new file under `short/`, `medium/`, or `in-depth/` (e.g., `.agents/skills/deep-research/templates/medium/systems-audit.en.md`).
  2. Register it in `.agents/skills/deep-research/templates/manifest.yaml`:
     ```yaml
     medium-systems-en:
       depth: medium
       language: en
       modes: [literature-review, gap-analysis]
       path: medium/systems-audit.en.md
       target_words: "3500-6500"
       required_headings:
         - "Executive Summary"
         - "Systems & Latency Audit"
         - "Comparative Matrix"
         - "Categorized Annotated Bibliography"
     ```
  3. Verify the template and headings resolve cleanly:
     ```bash
     .agents/skills/deep-research/.venv/bin/python -m pytest -v .agents/skills/deep-research/tests/test_templates_and_refs.py
     ```

### 2. Updating Prompts, Blueprints & Subagent Instructions

Edit the file matching the layer you want to change:

| What to Change | File to Edit |
| :--- | :--- |
| **Canonical user prompt examples** | `example_prompts/general_ai.md`, `application_driven.md`, `robotics_cv.md` *(copy or add new `.md` files for your subfield)* |
| **Domain framing blueprints & default table columns** | `.agents/skills/deep-research/references/research-blueprints.md` |
| **Mode axes, tool budgets & `research` subagent prompt** | `.agents/skills/deep-research/references/workflows-and-modes.md` |
| **Top-level orchestration, depth defaults & routing** | `.agents/skills/deep-research/SKILL.md` *(keep under 200 lines for progressive disclosure)* |
| **Venue lists, API tactics & paywall rules** | `.agents/skills/deep-research/references/ai-venues-and-sources.md` |
| **Citation rigor & critique/figure rules** | `.agents/skills/deep-research/references/citations-and-rigor.md`, `references/visual-figures-and-critique.md` |
| **EN/VI writing & humanizer rules** | `.agents/skills/deep-research/references/writing-style-en.md`, `references/writing-style-vi.md` |
| **Adversarial quality checks** | `.agents/skills/deep-research/evals/evals.json` |

After editing templates or prompts:
1. Run the test suite to verify `SKILL.md` line limits, relative links, and `manifest.yaml` headings:
   ```bash
   .agents/skills/deep-research/.venv/bin/python -m pytest -v .agents/skills/deep-research/tests
   ```
2. Re-sync any installed copy (unless you installed with `--link`):
   ```bash
   ./install.sh --global --skip-env
   # or: ./install.sh --target /Volumes/Alex/agent_skills/antigravity --skip-env
   ```

## Running Tests

```bash
.agents/skills/deep-research/.venv/bin/python -m pytest -v .agents/skills/deep-research/tests
```
