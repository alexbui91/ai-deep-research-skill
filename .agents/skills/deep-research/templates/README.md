# Managed Report Templates

This directory stores customizable Markdown report templates organized by **depth tier** (`short/`, `medium/`, `in-depth/`) and **language** (`.en.md`, `.vi.md`), registered in [manifest.yaml](./manifest.yaml).

## How to Select & Adapt Templates

1. Pick the template matching `(depth, mode, language)` from `manifest.yaml`.
2. **Adapt domain columns freely:** Table headers shown inside templates are defaults (derived from `research-blueprints.md`). Rename or tailor columns to the exact research domain (e.g., NLP, CV, RL, Graph Mining, Systems) while preserving the required top-level `H2` headings checked by `scripts/validate_report.py`.
3. **Never leave template comments or placeholders** (`<!-- ... -->`, `_TBD_`, `{...}`) in the finished report.
4. **Export compatibility:** All templates use standard GFM Markdown, inline/display LaTeX (`$...$`, `$$...$$`), and YAML frontmatter supported directly by `scripts/md_to_pdf.py` and `scripts/md_to_docx.py`.
