# Citations, Source Tiering & Epistemic Rigor

---

## 1. Inline Citation Format

### Final Report Paragraphs (`report.md`)
Use clean inline links without parenthetical provenance metadata:

```markdown
[FirstAuthor et al. (Year, Venue/Preprint)](https://url)
```

> **Rule:** Remove all inline tags such as `(accessed 2026-12-18, confidence: High, tier: Primary-PeerReviewed)` or `, reading_depth: abstract-only` from report paragraphs. Report tier, confidence, and paywall/`abstract-only` status only in the annotated bibliography (`*(Tier | Confidence)*`), structured audit tables, or dedicated callout blocks (e.g., `> **Confidence: Low**`).

### Research Notes (`notes/*.md`) & Verification
During evidence gathering and in per-axis working notes, keep full verification metadata immediately after every claim, metric, or architectural assertion:

```markdown
[FirstAuthor et al. (Year, Venue/Preprint)](https://url) (accessed YYYY-MM-DD, confidence: High|Medium|Low, tier: Primary-PeerReviewed|Primary-Preprint|Secondary)
```

For paywalled works where only the abstract/metadata was read, append `, reading_depth: abstract-only` in the notes.

---

## 2. Source Tiers & Confidence Ladder

### Source Tiers
- **Primary-PeerReviewed**: Accepted main-track conference papers (NeurIPS, ICML, ICLR, CVPR, ICCV, ECCV, ACL, EMNLP, AAAI, IJCAI, ICDM, KDD, CoRL, RSS, ICRA, etc.) and peer-reviewed journals (IEEE TPAMI, TKDE, TNNLS, TIP, TCSVT, TGRS, T-RO, RA-L, JMLR, TMLR, IJCV, ACM CSUR, etc.). Note *Oral / Spotlight / Best Paper* vs. *Poster / Findings / Workshop*.
- **Primary-Preprint**: arXiv preprints, active/rejected/withdrawn OpenReview submissions, official lab technical reports. Never attribute an arXiv preprint to a conference without verifying proceedings or OpenReview acceptance.
- **Secondary**: Official GitHub repositories, benchmark leaderboards, lab blogs, survey summaries. Acceptable for implementation/runtime signals, never as sole validation of SOTA empirical claims.

### Confidence Levels
| Level | Criteria |
| :--- | :--- |
| **High** | 2+ independent primary/established sources agree, or directly verified in peer-reviewed proceedings + open-source code/reproduction. |
| **Medium** | 1 primary source (single peer-reviewed paper, preprint, or official technical report). |
| **Low** | Single blog/leaderboard, unverified vendor claim, `abstract-only` inference, or analytical extrapolation. |

Critical claims (field-wide SOTA rankings, macro trend shifts, cross-paper performance comparisons) require **High** confidence or an explicit callout warning:

```markdown
> **Confidence: Low** — Supported by a single preprint/vendor report; treat as directional pending independent reproduction.
```

---

## 3. Conflict Surfacing, Eval Parity & Saturation Audits

1. **Surface Disagreements Explicitly**:
   ```markdown
   > **Conflicting Evidence:** [Paper A (2025, ICLR)](url-a) reports +4.2% gain on Benchmark X, whereas [Paper B (2025, NeurIPS)](url-b) observes -0.8% under matched FLOPs. Likely cause: Paper A tunes prompt/augmentation budget per split while Paper B uses fixed zero-shot protocol.
   ```
2. **Separate Evidence Regimes**: Never mix simulation-only scores, synthetic corruption overlays, or vendor marketing figures with real-world, multi-seed reproduced evaluations without explicit labels.
3. **Audit Plumbing & Eval Drift**: When comparing two models on shared benchmarks (e.g., COCO, MMLU, SWE-bench, LIBERO, SimplerEnv), explicitly check and note differences in:
   - Input views / context lengths / proprioception / preprocessing latency
   - Parameter count vs. active parameter count / fine-tuning data volume
   - Cleaned vs. raw evaluation splits, seed counts, or undisclosed human-in-the-loop (HITL) retries
   - Benchmark saturation (ceiling > 95% or data contamination warnings)

---

## 4. Categorized Annotated Bibliography Format

Conclude `medium` and `in-depth` reports with a categorized annotated bibliography grouped by sub-area/paradigm:

```markdown
### Category N: {Sub-Area / Paradigm Name}
1. **[Short Title — FirstAuthor et al. (Year, Venue/Preprint)](url)** *(Tier | Confidence)* — 1–2 sentences covering core mechanism/inductive bias, key empirical result or compute footprint, and main limitation or relevance to this study.
```
