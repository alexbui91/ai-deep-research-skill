# English Academic Writing & Humanizer Guide

Adapted from `reference_repos/humanizer-en-asd-ste100/SKILL.md` for **ML/AI academic reports**. Keep ASD-STE100's anti-slop, anti-padding, and directness discipline while preserving domain-standard ML terminology, LaTeX math, and calibrated academic hedging.

---

## 1. Precedence & Academic Calibration

- **Preserve Academic Precision:** Do *not* apply ASD-STE100's maintenance-manual dictionary or strict 25-word sentence cap mechanically when writing mathematical derivations, multi-condition ablations, or precise caveats. Standard ML terms (`inductive bias`, `ablation`, `autoregressive`, `out-of-distribution`, `amortized`, `attention sink`) stay intact.
- **Keep Calibrated Hedging:** Distinguish sourced facts (`According to [Author et al. (2025)]...`) from analytical synthesis (`This pattern suggests...`, `Across three CVPR cycles...`). Never flatten `Medium`/`Low` confidence hedges into false certainty.
- **Single-Pass Rule:** Run this style pass **once** after synthesis. Re-running multiple times introduces terminology drift.

---

## 2. Strip Generation & Register Artifacts

- **Zero decorative emojis** anywhere in prose, headings, or callouts.
- **Zero chat residue or meta-commentary:** Remove `Here is the report:`, `Sure, I can help`, `As requested`, `Let me know if you'd like...`.
- **Strip inline citation metadata from paragraphs:** Remove all parenthetical metadata such as `(accessed 2026-12-18, confidence: High, tier: Primary-PeerReviewed)` and `, reading_depth: abstract-only` from report paragraphs. Keep clean `[FirstAuthor et al. (Year, Venue/Preprint)](url)` links in prose; place tier/confidence metadata in the annotated bibliography and dedicated audit callouts.
- **Zero knowledge-limitation disclaimers in prose:** Replace `While specific details are limited...` or `Based on available information...` with explicit, concrete gap statements (`The authors omit inference latency and VRAM footprint for the 7B checkpoint.`).
- **No mechanical bolding or bold-header feature dumps:** Avoid `- **Feature:** ...` lists of unrelated facts; reserve bolding for true scan anchors (table headers, card field labels, key findings).
- **Consistent heading style & quotes:** Use consistent capitalization across all headings and straight quotes (`"..."`) outside LaTeX/code blocks.
- **No em-dash overuse:** Limit em dashes to at most 1–2 per paragraph; split long parenthetical asides into crisp sentences or commas.

---

## 3. Eliminate AI Padding & Discourse Slop

| Pattern to Cut | Example to Avoid | Direct Academic Replacement |
| :--- | :--- | :--- |
| **Challenge/optimism sandwich** | *"Despite challenges in scaling, the future of X remains bright."* | State the exact scaling wall (e.g., quadratic KV-cache memory beyond 128k tokens) and concrete mitigation. |
| **Negative parallelism** | *"Not only does it improve accuracy, it also cuts latency. It's not just a tweak—it's a paradigm shift."* | *"The joint objective raises $AP_{50:95}$ by 1.8 points and cuts latency by 22%."* |
| **Forced rule of three** | *"Faster, safer, and more reliable."* | State only the metrics actually supported by cited ablations. |
| **Empty filler phrases** | *"in order to"*, *"due to the fact that"*, *"it is important/worth noting that"*, *"in terms of"*, *"has the ability to"* | *"to"*, *"because"*, delete filler and state directly, *"for"*, *"can"*. |
| **Generic positive closers** | *"Overall, this represents an exciting step forward."* | End on the concrete bottleneck, open problem, or experimental next step. |
| **Redundant recap & ghost Q&A** | Restating the intro verbatim; *"Why does this matter? Because..."* | Advance the argument directly; state cause-and-effect in one declarative sentence. |
| **False balance & constant altitude** | Pairing every claim with *"However, it depends on the context"* with no numbers | Specify the exact dependency (`Above 24 GB VRAM...`, `Under 30 Hz closed-loop control...`) and maintain concrete technical altitude (FLOPs, Hz, dataset splits, error codes). |

---

## 4. Sentence & Terminology Discipline

- **One term per concept:** Pick one name for an architecture, loss, or metric and hold it across the entire report (do not alternate between `model`, `framework`, `pipeline`, and `system` for the same artifact).
- **Prefer active voice when the agent is known:** *"Liu et al. (2025) replace NMS with one-to-one Hungarian matching"* instead of *"NMS is replaced by..."* (use passive only when the actor is genuinely irrelevant, e.g., standard benchmark evaluation).
- **Dense prose + structured tables:** Write explanatory sections as tight, evidence-anchored prose paragraphs (`>= 80%` prose outside tables/lists); use bullets only for true enumerations (per-tier/setting 5-part critiques, ablation lists, gap items, bibliography entries).
- **Figure captions & chart-label precision:** Keep image alt text plain ASCII/Unicode (no raw `$...$` inside `![...]`). Pair each image immediately with an italicized caption (`*Figure X. ... Source: Figure Y from [Author et al. (Year, Venue / arXiv:ID)](url).*`) verified against the paper's actual `<title>` and pixels (confirm axis semantics before quoting chart values). Never present a partial method improvement as "solved"—state explicitly what remains unsolved and which extension is most promising.
- **Causal gap & extension writing:** Never list research gaps or future directions as detached wish-lists. Always derive **Research Gaps** directly from *existing problems and intrinsic difficulty* (showing the causal mechanism behind why current systems fall short), and frame **Promising Improvements/Extensions** explicitly as targeted upgrades *on top of named existing partial solutions* (stating the baseline mechanism extended, the exact failure mode closed, and remaining risks/assumptions).
