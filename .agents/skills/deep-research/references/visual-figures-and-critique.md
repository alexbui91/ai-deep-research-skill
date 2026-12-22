# Visual Figures, Per-Tier/Setting Critique & HTML/PDF Rendering

Use this guide when enriching `medium` or `in-depth` reports (especially multi-tier paradigm reviews, problem-settings taxonomies, and architectural/mathematical deep dives) with **authentic figures from primary papers** and **structured technical critiques**.

---

## 1. Sourcing Authentic Figures from Primary Papers

Never fabricate, approximate, or hallucinate method diagrams when authentic peer-reviewed or preprint figures are legally accessible. Always retrieve figures directly from primary open-access sources (arXiv, OpenReview, CVF, PMLR, author PDFs) and cite the exact figure number and source paper.

### Figure Coverage Targets
1. **Paradigm / Stack Tiers** (1 iconic figure per tier): teaser, rollout, or high-level system overview showing how that tier operates end-to-end.
2. **Problem Settings Taxonomy** (1–2 figures per setting): visual proof of the physical/operational failure mode, dataset complexity, or benchmark environment (e.g., occlusion clutter, transparent depth dropout, DLO insertion, counterfactual bias).
3. **Architectural, Mathematical & Systems Mechanics** (1+ fundamental figure per core method/sub-topic): architecture blocks, mathematical formulations/pipelines (e.g., diffusion/flow heads, tokenization pipelines, sync blocks, async chunking timelines, inference-time steering).

### Two-Stage Extraction Workflow

#### Stage A — Prefer arXiv HTML (`https://arxiv.org/html/<id>`)
1. Probe `HEAD https://arxiv.org/html/<id>` for HTTP `200` and fetch the HTML.
2. Parse `<title>` (verify the **exact paper title** behind the ID—do not assume an alias matches) and every `<figure class="ltx_figure">` tag for `<img>` `src` paths and `<figcaption>` text.
3. Select the figure whose caption matches your target role (overview/teaser for tiers, failure/dataset/task for problem settings, architecture/method/pipeline for mechanics) and download the original PNG/JPEG directly (preserving native resolution).

#### Stage B — High-DPI PDF Crop Fallback (`https://arxiv.org/pdf/<id>`)
When arXiv HTML leaves a figure's `<img>` empty (common for vector PDFs, TikZ, or embedded SVG objects) or returns `404`:
1. Download the PDF from `https://arxiv.org/pdf/<id>` to a scratch directory.
2. Use PyMuPDF (`pymupdf` / `fitz`) text search to locate the exact page containing `"Fig. N"` or `"Figure N"`.
3. Render a 150 DPI preview PNG of that page and **visually inspect it** to determine exact normalized crop bounds (`x0, y0, x1, y1`) excluding body text and captions (your Markdown caption supplies attribution cleanly).
4. Re-crop at **220–250 DPI** directly into `./assets/`.

### Mandatory Visual & Epistemic Verification Checklist
- Open **every** extracted or cropped image visually before embedding: confirm crisp resolution, zero clipped labels/arrows/borders, and exact match to the cited paper/figure.
- Re-check plotted numbers directly on high/medium-res figure pixels **before** quoting them in prose—verify axis semantics (e.g., *failure/bias rate going down* vs. *success rate going up*).
- Keep `./assets/` organized by role (e.g., `assets/tiers/`, `assets/problem_settings/`, `assets/mechanics/`) and use **relative paths** in Markdown (`![alt](assets/...)`).
- Delete unused spare downloads so **zero orphan files** remain on disk, and verify `0` missing, `0` corrupt, and `0` unintended duplicate embeds.

### Caption & Markdown Hygiene
- Keep image alt text plain ASCII/Unicode (`SE(3)`, `SIM(3)`, `pi_0`)—avoid raw `$...$` inside `![...]` alt text.
- Place an italicized caption on the line immediately after each image so PDF/HTML renderers can lock image + caption together inside `<figure>`:
  ```markdown
  ![Tier 1: GraspSplats 3D feature splatting overview](assets/tiers/tier1_graspsplats.png)

  *Figure T1. Brief technical explanation of what the figure shows and why it matters. Source: Figure 1 from [FirstAuthor et al. (Year, Venue / arXiv:ID)](https://arxiv.org/abs/ID).*
  ```
- Caption each figure using the **actual retrieved title and figure number** of the source URL. If an arXiv ID in draft notes was mislabeled under a neighboring paper's alias, correct the caption to match the retrieved primary source explicitly.

---

## 2. Structured Technical Critique for Every Tier & Problem Setting

Tables compress comparisons, but readers need explicit context and causal reasoning beneath each **Paradigm Tier** and each **Problem Setting** (or right after its gallery figure). Always open with a **brief 1–2 sentence introduction** explaining *what this tier or setting is* before diving into difficulty, never claim a problem is "solved"—explicitly derive **research gaps from difficulty + existing problems**, and propose **extensions built directly on top of existing partial solutions**:

```markdown
{Brief 1–2 sentence introduction explaining **what this tier or setting is**: its core paradigm/task, typical inputs/outputs or physical environment, and its role in the broader stack—written before the Difficulty bullet.}

- **Difficulty:** What makes this tier or physical/operational setting intrinsically hard (physics, DoF/dimensionality, partial observability, latency/Hz ceilings, data scaling, math/kinematics, or reward/supervision ambiguity).
- **Existing Problems:** Concrete failure modes, empirical collapses, compute/VRAM walls, negative results, and evaluation blind spots (cite exact numbers and datasets/benchmarks).
- **Research Gap (Given Difficulty & Existing Problems):** Explicitly trace *why* the intrinsic difficulty combined with existing failures leaves a specific, unresolved bottleneck across retrieved literature (e.g., *"Because [difficulty] causes [existing problem], no current method provides [missing capability]"*; cross-reference Gap IDs such as `G1`, `G3` when present).
- **Approach of Current Methods (Partial Coverage):** Core mechanisms/inductive biases of leading works with empirical gains—explicitly stating *why* each solution only *partially* addresses the problem and where it still breaks.
- **Promising Improvements & Extensions on Partial Solutions:** Concrete, testable extensions built *directly* on top of named existing partial solutions (specify which baseline mechanism is extended, what delta resolves its remaining break point, expected trade-off, and key assumptions/risks—never generic *"collect more data"* wishes).
```

### Quality Bar
- Ground every metric in retrieved primary sources (or label `[Preprint]` / `abstract-only` / `Low` confidence clearly in tables, bibliography, or dedicated callouts).
- Keep prose free of parenthetical verification tags like `(accessed YYYY-MM-DD, confidence: ..., tier: ...)`—link cleanly via `[Author et al. (Year, Venue)](url)`.
- Tie **Research Gap** and **Promising Extensions** directly to concrete mechanisms rather than generic wishes (avoid *"future work should collect more data"* → specify *which* missing modality, split, or physical constraint).

---

## 3. Alternative PDF Export (`scripts/md_to_pdf_chrome.py`: Chrome Headless + Offline MathML)

When `xelatex` is unavailable (so [md_to_pdf.py](../scripts/md_to_pdf.py) cannot run) or when you want clickable PDF Tables of Contents, embedded local figures, and native PDF sidebar bookmarks, run [md_to_pdf_chrome.py](../scripts/md_to_pdf_chrome.py) (`python md_to_pdf_chrome.py report.md -o report.pdf`; add `--no-toc-page-break` to keep compact TOCs inline). It uses `mistune`, offline `latex2mathml`, `Pillow`, and `PyMuPDF` (`pymupdf`) with Google Chrome/Chromium headless (`--headless=new --print-to-pdf=...`):

1. **Avoid `#harmful-link` image stripping:** `mistune` v3 sanitizes `file://` URLs to `#harmful-link`. The script stages optimized copies into a temp `opt_assets/` subfolder next to the generated HTML and links them with **relative paths** (`opt_assets/<file>`), asserting `html.count("#harmful-link") == 0` before printing.
2. **Optimize only staged copies (never overwrite `assets/`):** Downscales wide images (max width `1650 px`) and converts large opaque PNGs (`>380 KB`) to quality-88 JPEG in the temp dir to keep final PDFs crisp yet nimble.
3. **Lock image + caption together:** Wraps adjacent `<p><img ...></p><p><em>Figure ...</em></p>` pairs inside `<figure class="report-fig">` with `break-inside: avoid; page-break-inside: avoid;`, and keeps bold figure headers glued via `break-after: avoid;`.
4. **Clickable Table of Contents & PDF sidebar bookmarks:**
   - Generates deterministic **ASCII-safe `id` slugs** (`unicodedata.normalize("NFKD", ...)` + `urllib.parse.unquote` fallback when reading PDF destinations) on every `<h2>`, `<h3>`, and `<h4>` so Chrome's PDF percent-encoding never breaks internal links containing Unicode or math (e.g., `$\pi_0$`).
   - Whenever `## Table of Contents`, `## Contents`, or `## Mục lục` appears, replaces the following nested `<ul>`/`<ol>` with a single `<nav class="toc-nav">` containing `<a href="#slug">` rows, dotted leaders, and right-aligned tabular page numbers (preventing duplicate TOC boxes).
   - Performs a **two-pass render** using `pymupdf` `doc.resolve_names()` to stamp exact 1-based page numbers without shifting pagination, then writes a collapsible PDF Outline/Bookmarks tree via `doc.set_toc(...)`. Reports with `>= 12` headings place the TOC on its own page automatically unless `--no-toc-page-break` is passed.
5. **Always inspect rendered PDF pages visually:** Verify page count, total PDF image xref count (`sum(len(p.get_images()) for p in doc)`), clickable TOC link count (`LINK_NAMED`), PDF bookmarks (`doc.get_toc()`), MathML rendering, table headers, and trailing page balance (avoid lonely 2–3 line final pages).
