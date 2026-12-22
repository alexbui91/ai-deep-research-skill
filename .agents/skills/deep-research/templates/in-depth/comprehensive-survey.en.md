---
title: "{TOPIC}"
mode: "{literature-review|trend-analysis|gap-analysis|idea-brainstorm}"
depth: "in-depth"
language: "en"
date: "{YYYY-MM-DD}"
time_horizon: "{YEAR_RANGE}"
assumptions: "{EXPLICIT_SCOPE_AND_VENUE_ASSUMPTIONS}"
---

# {TOPIC}

> **Mode:** {mode} | **Depth:** In-Depth Comprehensive Report | **Time Horizon:** {YEAR_RANGE} | **Date:** {YYYY-MM-DD}
>
> **Scope, Venues & Assumptions:** {EXPLICIT_SCOPE_AND_VENUE_ASSUMPTIONS}

## Executive Summary

{5–8 crisp sentences synthesizing the full landscape, dominant paradigm trade-offs, multi-cycle trajectory, highest-severity gaps, and validated research opportunities.}

## Multi-Tier Stack & Problem Settings Taxonomy

### Paradigm / Stack Comparison
| Paradigm Tier | Input / Intermediate Representation | Action / Output Space | Generalization & Robustness | Latency / Throughput / Hz | Data / Supervision | Deployment Readiness | Representative Works |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| {Tier 1} | {Representation} | {Output} | {Generalization} | {Latency} | {Data} | {Readiness} | {Citations} |

#### Visual Gallery & Technical Analysis: Paradigm Tiers

**Tier 1 — {Tier Name} (`{Representative Model}`)**

![Tier 1: {Plain-text description}](assets/tiers/tier1_{slug}.png)

*Figure T1. {What the figure shows and why it represents this tier.} Source: Figure {N} from [{Author et al. (Year, Venue / arXiv:ID)}](https://arxiv.org/abs/{ID}).*

{Brief 1–2 sentence introduction explaining **what this tier is**: its core paradigm, typical inputs/outputs or control interface, and its role within the broader stack—before breaking down difficulty.}

- **Difficulty:** {Core intrinsic difficulty: physics, DoF, latency, observability, data scaling, or math/kinematics.}
- **Existing Problems:** {Concrete failure modes, empirical collapses, VRAM/compute bottlenecks, and eval blind spots.}
- **Research Gap (Given Difficulty & Existing Problems):** {Why difficulty + existing failures leave a specific unsolved bottleneck; link Gap IDs if applicable.}
- **Approach of Current Methods (Partial Coverage):** {How leading works mitigate the problem, with exact metrics, and explicitly why each solution remains partial.}
- **Promising Improvements & Extensions on Partial Solutions:** {Targeted extensions built directly on named partial solutions above: what delta closes the remaining break point, trade-offs, and key risks.}

### Problem Settings Taxonomy
| Problem Setting | Operational / Physical Failure Mode | Core Academic Hypothesis & Inductive Bias | Key Datasets & Metrics | Representative Works |
| :--- | :--- | :--- | :--- | :--- |
| {Setting 1} | {Failure Mode} | {Hypothesis} | {Datasets / Metrics} | {Citations} |

#### Visual Gallery & Technical Analysis: Problem Settings

**Setting 1 — {Setting Name}**

![Setting 1: {Plain-text description}](assets/problem_settings/s1_{slug}.png)

*Figure P1. {What physical/operational failure mode or benchmark setup the figure demonstrates.} Source: Figure {N} from [{Author et al. (Year, Venue / arXiv:ID)}](https://arxiv.org/abs/{ID}).*

{Brief 1–2 sentence introduction explaining **what this setting is**: the concrete task, physical/operational environment, and target objective defining this regime—before breaking down difficulty.}

- **Difficulty:** {Core physical/operational hardness of this setting.}
- **Existing Problems:** {Concrete failure modes and empirical gaps against deployment requirements.}
- **Research Gap (Given Difficulty & Existing Problems):** {Why this setting's difficulty + existing failures remain unresolved in current datasets, representations, or policies.}
- **Approach of Current Methods (Partial Coverage):** {Mechanisms and metrics of current works—explicitly noting where they still break.}
- **Promising Improvements & Extensions on Partial Solutions:** {Targeted extensions built directly on top of named partial solutions, addressing their specific break point, plus assumptions/trade-offs.}

## Architectural, Mathematical & Systems Mechanics

{Deep dive into formulations, loss objectives, end-to-end vs. naive pipeline stacking, compute/VRAM/active-parameter floors, fine-tuning feasibility, and hardware/edge constraints. Embed fundamental architecture/method figures directly from primary papers (`assets/mechanics/...`) immediately beneath each core method paragraph, with exact paper title and figure number attribution.}

### Architectural & Systems Trade-off Matrix
| Design Paradigm | Parameter / Compute Overhead | Inference Latency Impact | Supervision Requirements | Real-World Generalization |
| :--- | :--- | :--- | :--- | :--- |
| {Design A} | {Overhead} | {Latency} | {Supervision} | {Generalization} |

## Multi-Cycle Trends & Paradigm Transitions

{Track shifts across consecutive venue cycles (`2023 -> 2026`), separating **Observed Signals** from **Forecasts/Speculation**.}

## Benchmark Saturation & Evaluation Parity Audit

{Separate synthetic/simulation-only benchmarks from real-world multi-trial evaluations; flag saturated suites, split/plumbing drift, missing preprocessing latency, and undisclosed HITL.}

## Evidence-Linked Research Gap Matrix

| Gap ID | Category | Bottleneck & Mechanism Failure | Supporting Evidence (Papers / OpenReview / Negative Results) | Severity |
| :--- | :--- | :--- | :--- | :--- |
| G1 | {Methodological / Eval / Systems / Safety} | {Bottleneck} | {Citations} | {Critical / High} |

## Novelty-Verified Idea Cards & Validation Plans

### Idea 1: {Title}
- **Gap Addressed:** {G1}
- **Core Hypothesis:** {Hypothesis}
- **Proposed Mechanism:** {Formulation / architecture / algorithm}
- **Key Assumptions & Failure Modes:** {Where it fails}
- **Novelty & Overlap Audit:** {Closest OpenReview / arXiv / top-venue works and concrete delta}
- **Minimal Validation Plan:** {Datasets, baselines, metrics, ablations}
- **Anticipated Reviewer Objections:** {Likely criticisms and concrete pre-emptive checks}

## Conflicts, Limitations & Unresolved Questions

{Document all source disagreements, `Low`-confidence claims, `abstract-only` paywall restrictions, and methodology revisions from Pass 2.}

## Categorized Annotated Bibliography

### Category 1: Foundational & Survey Works
### Category 2: Core Paradigm Architectures
### Category 3: Application-Driven & Systems Formulations
### Category 4: Benchmarks, Audits & Negative Results
1. **[Short Title — FirstAuthor et al. (Year, Venue/Preprint)](https://url)** *(Tier | Confidence)* — 1–2 sentences summarizing mechanism, key numbers, and limitations.
