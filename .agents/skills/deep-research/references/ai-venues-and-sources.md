# AI Research Sources, Venues & Retrieval Strategy

Use this guide when discovering papers, verifying peer-review status, mining reviews/rebuttals, or locating open-access mirrors.

---

## 1. Preprints, Open Peer Review & Bibliometric APIs

Use `scripts/academic_search.py` (or direct `curl`/Python calls via `run_command`) alongside `search_web`:

| Source | Best Used For | Key Access / Retrieval Tactics |
| :--- | :--- | :--- |
| **OpenReview** (`openreview.net`) | ICLR, NeurIPS, ICML, CoRL, TMLR, ARR — **reviews, meta-reviews, rebuttals, scores, accept/reject/withdraw status** | Query `api2.openreview.net/notes?content.title=...` or `api.openreview.net` (older venues). Search `site:openreview.net` for weakness sections and author rebuttals to anchor research gaps. |
| **arXiv** (`arxiv.org`) | Latest preprints (`cs.AI`, `cs.LG`, `cs.CV`, `cs.CL`, `cs.IR`, `cs.NE`, `cs.RO`, `cs.CR`, `stat.ML`) | Query `export.arxiv.org/api/query`. Check version history (`v1`, `v2+`) and cross-check whether the preprint was later accepted at a peer-reviewed venue. |
| **Semantic Scholar** (`semanticscholar.org`) | Citation counts, influential citations, reference/citing graphs, TLDRs | Query `api.semanticscholar.org/graph/v1/paper/search` for backward snowballing (seminal refs) and forward snowballing (recent follow-ups). |
| **OpenAlex & DBLP** (`openalex.org`, `dblp.org`) | Venue & year disambiguation, author bibliographies, OA PDF URLs | Query `api.openalex.org/works` and `dblp.org/search/publ/api` to verify exact proceedings track vs. workshop paper. |
| **Hugging Face Papers & GitHub** | Trending ML papers, open weights, ablation scripts, issue-tracker failure reports | Check `huggingface.co/papers` and official repositories for reproducibility, VRAM/runtime notes, and real-world bugs. |
| **Robotics, Systems & Engineering Proceedings / Publishers** | OA proceedings (`usenix.org`, `proceedings.mlsys.org`, `roboticsproceedings.org`, `proceedings.mlr.press`, `dl.acm.org` OpenTOC/OA) and paywalled archives (`dl.acm.org`, `ieeexplore.ieee.org`, `journals.sagepub.com`, `science.org/journal/scirobotics`, `sciencedirect.com`, `link.springer.com`, `onlinelibrary.wiley.com`, `liebertpub.com`) | Search `site:usenix.org`, `site:proceedings.mlsys.org`, `site:roboticsproceedings.org`, `site:proceedings.mlr.press`, `site:openreview.net`, `site:dl.acm.org`, and `site:ieeexplore.ieee.org`; pair paywalled hits with `arxiv.org` (`cs.RO`, `cs.OS`, `cs.DC`, `cs.AR`, `cs.PF`, `cs.PL`, `cs.NI`) or OpenAlex/Semantic Scholar OA PDFs. |
| **Google Scholar** (`scholar.google.com`) | Cross-publisher citation discovery | Use selectively (or via `browser` subagent when needed); never attempt to bypass anti-bot or CAPTCHA gates. |

---

## 2. Top-Tier Conferences & Proceedings

### Core ML & General AI
- **NeurIPS** (`proceedings.neurips.cc`, OpenReview) — Main track, Datasets & Benchmarks track, Oral/Spotlight vs. Poster/Workshop
- **ICML** (`proceedings.mlr.press` / PMLR, OpenReview)
- **ICLR** (OpenReview — Oral/Spotlight/Poster + rejected/withdrawn for negative-result signals)
- **AAAI** (`ojs.aaai.org`), **IJCAI** (`ijcai.org/proceedings`)
- **AISTATS**, **UAI**, **COLT** (PMLR), **ECAI**

### Computer Vision & Multimodal
- **CVPR**, **ICCV**, **ECCV** (`openaccess.thecvf.com`, `ecva.net`)
- **WACV**, **BMVC**, **SIGGRAPH** / **SIGGRAPH Asia** (ACM DL)

### NLP & Computational Linguistics
- **ACL**, **EMNLP**, **NAACL**, **EACL**, **COLING**, **TACL**, **Findings of ACL/EMNLP** (`aclanthology.org` — full OA proceedings & BibTeX)

### Data Mining, Web, IR & Databases
- **IEEE ICDM** (IEEE Xplore), **ACM SIGKDD (KDD)**, **TheWebConf (WWW)**, **SIGIR**, **WSDM**, **CIKM** (ACM DL), **SDM** (SIAM), **PAKDD**, **VLDB**, **ICDE**

### Robotics, Systems, Optimization, Mobile & Domain AI
- **Robotics Tier-1 Flagships & Single-Track Leaders**: **ICRA**, **IROS**, **CoRL** (`proceedings.mlr.press` / OpenReview), **RSS** (`roboticsproceedings.org`) — see Section 4.
- **Robotics Specialized Conferences**: **HRI**, **WAFR**, **ISRR**, **Humanoids**, **RoboSoft**, **CASE**, **RO-MAN**, **ICORR**.
- **OS, Systems & Networking**: **OSDI**, **SOSP**, **ATC** *(ACM SIGOPS 2026+, formerly USENIX)*, **EuroSys**, **NSDI**, **FAST**, **SoCC**, **Middleware**, **HotOS**, **USENIX Security**, **SAIS**, **VEE**, **SYSTOR**, **APSys** — see Section 5.
- **Architecture, Compilers, HPC & ML Systems**: **ASPLOS**, **ISCA**, **MICRO**, **HPCA**, **PLDI**, **OOPSLA**, **POPL**, **PPoPP**, **CGO**, **PACT**, **SC**, **HPDC**, **ICS**, **SIGMETRICS**, **MLSys** — see Section 5.
- **Mobile, Ubiquitous & Edge/Sensing**: **MobiCom**, **MobiSys**, **UbiComp / IMWUT** *(with **ISWC**)*, **SenSys** *(merged w/ **IPSN** & **IoTDI**)*, **PerCom**, **HotMobile**, **RTSS**, **RTAS**, **EMSOFT**, **SIGCOMM**, **CoNEXT**, **IMC**, **MobiHoc** — see Section 5.
- **Control, Speech, Agents & Bio AI**: **CDC**, **ACC**, **AAMAS**, **ICASSP**, **Interspeech**, **RECOMB**, **ISMB**.

---

## 3. Top-Tier Journals & Transactions

- **IEEE Transactions & Letters**: **IEEE TPAMI**, **IEEE TKDE**, **IEEE TNNLS**, **IEEE TIP**, **IEEE TCSVT**, **IEEE TGRS**, **IEEE T-RO**, **IEEE RA-L**, **IEEE RAM**, **IEEE/ASME T-MECH**, **IEEE T-ASE**, **IEEE T-CDS**, **IEEE T-IV**, **IEEE T-ITS**, **IEEE TAC**, **IEEE TASLP**, **IEEE TMM**, **IEEE TAI**.
- **Core ML & AI Journals**: **JMLR** (`jmlr.org`), **TMLR** (`openreview.net/group?id=TMLR`), **Artificial Intelligence (AIJ)**, **Machine Learning (MLJ)**, **Nature Machine Intelligence**.
- **Robotics Flagship & Specialist Journals**: **Science Robotics**, **IJRR**, **RCIM**, **Soft Robotics**, **JFR**, **AURO**, **RAS**, **ACM THRI**, **International Journal of Social Robotics**, **Advanced Intelligent Systems**, **JINT** *(see Section 4)*.
- **Vision, NLP, DM, Systems & Surveys**: **IJCV**, **ACM Computing Surveys (CSUR)** *(high-leverage for existing surveys)*, **ACM IMWUT** *(journal-first UbiComp track)*, **ACM TOCS**, **IEEE TC**, **IEEE TPDS**, **Computational Linguistics**, **Pattern Recognition**, **Neural Networks**, **Information Fusion**, **ACM TOIS**, **ACM TKDD**.

---

## 4. Robotics Journals, Conferences & Search Websites

Metrics below reflect 2025–2026 JCR / LetPub / OOIR snapshots alongside Google Scholar Robotics **h5-index** (2020–2024 window).

### A. Flagship & High-Impact General Robotics Journals

| Journal | Publisher & Search Site | Metrics (2025–2026 Snapshot) | Best Fit & Characteristics |
| :--- | :--- | :--- | :--- |
| **Science Robotics** | AAAS (`science.org/journal/scirobotics`) | IF ~25.5–27.5 · Q1 · h5: 106 | Premier multidisciplinary venue for landmark hardware/system breakthroughs (~86 papers/yr). |
| **IEEE Transactions on Robotics (T-RO)** | IEEE (`ieeexplore.ieee.org`) | IF ~10.5–11.1 · Q1 · h5: 98 | Flagship archival journal for foundational theory, control, perception, and unstructured-environment systems. |
| **The International Journal of Robotics Research (IJRR)** | SAGE (`journals.sagepub.com/home/ijr`) | IF ~5.0–7.7 · Q1 · h5: 71 | Historic cornerstone journal prized for mathematical rigor, thorough experiments, and long-form archival studies. |
| **IEEE Robotics and Automation Letters (RA-L)** | IEEE (`ieeexplore.ieee.org`) | IF ~5.3 · Q2 (JCR 2026; Q1 Scopus) · h5: 132 | Ranked #1 in Google Scholar Robotics h5-index; rapid-review letters supporting joint presentation at ICRA, IROS, or CASE. |
| **IEEE Robotics & Automation Magazine (RAM)** | IEEE (`ieeexplore.ieee.org`) | IF ~7.2–9.8 · Q1 | Accessible surveys, tutorials, and high-visibility system perspectives. |

### B. Specialized & Applied Q1/Top-Tier Robotics Journals

| Journal | Publisher & Search Site | Metrics (2025–2026 Snapshot) | Focus Area |
| :--- | :--- | :--- | :--- |
| **Robotics and Computer-Integrated Manufacturing (RCIM)** | Elsevier (`sciencedirect.com`) | IF ~11.4–12.3 · Q1 · h5: 100 | Industrial robotics, smart manufacturing, and factory automation. |
| **IEEE/ASME Transactions on Mechatronics (T-MECH)** | IEEE/ASME (`ieeexplore.ieee.org`) | IF ~7.3 · Q1 · h5: 81 | Actuation, sensing, control, and integrated mechatronic hardware. |
| **IEEE Transactions on Automation Science and Engineering (T-ASE)** | IEEE (`ieeexplore.ieee.org`) | IF ~6.4 · Q1 · h5: 83 | Automation engineering, planning, scheduling, and practical robotic systems. |
| **Soft Robotics** | Mary Ann Liebert (`liebertpub.com`) | IF ~5.5–6.1 · Q2 (JCR) / Q1 (Scopus) · h5: 61 | Compliant actuators, soft bodies, and bio-inspired robotics. |
| **Journal of Field Robotics (JFR)** | Wiley (`onlinelibrary.wiley.com`) | IF ~5.1–5.2 · Q2 (JCR 2026) · h5: 56 | Real-world outdoor deployment (aerial, marine, subterranean, agriculture). |
| **Autonomous Robots (AURO)** | Springer (`link.springer.com`) | IF ~4.3–6.0 · Q1 | Autonomy, navigation, SLAM, and multi-robot coordination. |
| **Robotics and Autonomous Systems (RAS)** | Elsevier (`sciencedirect.com`) | IF ~5.2–6.0 · Q1 · h5: 66 | Autonomous mobile systems, perception, and planning. |
| **ACM Transactions on Human-Robot Interaction (THRI)** | ACM (`dl.acm.org`) | IF ~5.5 · Q1 | Human-robot collaboration, interaction design, and user studies. |
| **International Journal of Social Robotics** | Springer (`link.springer.com`) | IF ~4.6 · h5: 67 | Social robotics, cognition, and human-centered robotics. |
| **IEEE Transactions on Cognitive and Developmental Systems (T-CDS)** | IEEE (`ieeexplore.ieee.org`) | IF ~4.7–4.9 · Q1 | Embodied intelligence, cognitive modeling, and developmental robotics. |
| **Advanced Intelligent Systems** | Wiley (`onlinelibrary.wiley.com`) | IF ~6.7 · h5: 78 | Broad interdisciplinary coverage across robotics, materials, and AI. |
| **Journal of Intelligent & Robotic Systems (JINT)** | Springer (`link.springer.com`) | IF ~3.1 · h5: 56 | UAVs/aerial robotics, control theory, and applied intelligent systems. |

### C. Top Robotics Conferences

| Conference | Scale / Format & Search Site | h5-index (h5-median) | Typical Cycle | Focus & Notes |
| :--- | :--- | :--- | :--- | :--- |
| **ICRA** *(IEEE Int. Conf. on Robotics and Automation)* | Multi-track flagship (~1,600–2,000 papers/yr) · `ieeexplore.ieee.org` | 129 (192) | Deadline ~mid-Sep · Conf ~May–Jun | Largest robotics venue across SLAM, manipulation, drones, hardware, and medical. |
| **IROS** *(IEEE/RSJ Int. Conf. on Intelligent Robots and Systems)* | Multi-track flagship (~1,200–1,500+ papers/yr) · `ieeexplore.ieee.org` | 92 (137) | Deadline ~early Mar · Conf ~Sep–Oct | 6 months offset from ICRA; includes fast-track revision pathways for rejected ICRA papers. |
| **CoRL** *(Conference on Robot Learning)* | Single-track selective (~200–265 papers/yr) · `proceedings.mlr.press` / `openreview.net` | 107 (179) | Conf ~Nov | Premier venue for robot learning, RL, diffusion policies, VLAs, and embodied AI. |
| **RSS** *(Robotics: Science and Systems)* | Single-track selective (~160–210 papers/yr) · `roboticsproceedings.org` | 83 (129) | Conf ~Jul | Selective community venue blending rigorous planning, control, theory, and robot learning. |

- **Leading Specialized Conferences**: **HRI** (`dl.acm.org` / `ieeexplore.ieee.org`, h5: 52, ~Mar), **WAFR** (`link.springer.com` SPAR — motion planning/algorithmic robotics), **ISRR** (`link.springer.com` SPAR — selective foundational symposium), **Humanoids** (`ieeexplore.ieee.org`), **RoboSoft** (`ieeexplore.ieee.org`, ~spring), **CASE** (`ieeexplore.ieee.org`, supports RA-L dual submission), **RO-MAN** & **ICORR** (`ieeexplore.ieee.org`).
- **Adjacent High-Signal Robotics Venues**:
  - *Journals*: **Nature Machine Intelligence** (IF ~23.9, Q1), **IEEE TPAMI** (IF ~18.6, Q1), **IEEE T-IV** (IF ~14.3, LetPub), **IEEE T-ITS** (IF ~8.4, Q1), **IJCV** (IF ~9.3, Q1), **IEEE TAC**.
  - *Conferences*: **CVPR**, **ICCV**, **ECCV** (3D perception, SLAM, embodied vision, VLAs); **NeurIPS**, **ICML**, **ICLR** (RL, world models, foundation policies); **AAAI**, **IJCAI** (planning & multi-agent systems); **CDC**, **ACC** (control theory).
- **Turnaround & Signal Note**: The **IEEE RA-L + ICRA/IROS/CASE** dual-submission track delivers journal-tier review in ~3–6 months vs. 6+ months per round at **T-RO** or **IJRR**. For foundation models, VLAs, or RL policies, **CoRL**, **RSS**, and top ML/CV venues typically lead multi-track hardware tracks by 1–2 years.

---

## 5. Computing, OS, Optimization & Mobile/Edge Systems Venues

### Key Landscape Updates (2025–2026)
- **ATC moved from USENIX to ACM SIGOPS:** USENIX discontinued its Annual Technical Conference after July 2025. ACM SIGOPS adopted it as the **ACM SIGOPS Annual Technical Conference (ATC)** (off-cycle Nov 2026, Hong Kong; resuming Jan deadline / summer schedule for **ATC 2027**, Jan 19, 2027, Rennes). USENIX remains active with **OSDI**, **NSDI**, **FAST**, **USENIX Security**, **HotOS**, and **SAIS** (Secure Agentic-AI Systems).
- **SenSys merged with IPSN and IoTDI:** Starting in 2026, **SenSys** is a unified ACM/IEEE flagship (*Int. Conf. on Embedded Artificial Intelligence and Sensing Systems*) with **2 submission deadlines per year**.
- **SOSP is now annual:** Rather than alternating biennially with OSDI, SOSP runs every year (2024 Austin, 2025 Seoul, 2026 Prague, 2027 Vancouver).

### A. Operating Systems & Core Systems Software

| Venue | Sponsor & Search Site | Cadence / Typical Cycle | Standing | Focus |
| :--- | :--- | :--- | :--- | :--- |
| **OSDI** | USENIX (`usenix.org`) | Annual (July; ~Dec due) | Flagship (CORE A*, CCF-A) | OS kernels, distributed systems, virtualization, storage, ML systems |
| **SOSP** | ACM SIGOPS (`dl.acm.org`) | Annual (Fall; ~Apr due) | Flagship (CORE A*, CCF-A) | Co-equal flagship with OSDI; systems software principles & practice |
| **ATC** | ACM SIGOPS *(formerly USENIX)* (`dl.acm.org` / `usenix.org`) | Annual (Summer; Jan due) | Tier-1 (CCF-A) | Practical, implementation-heavy systems across OS, cloud, storage, runtimes |
| **EuroSys** | ACM EuroSys (`dl.acm.org`) | Annual (Spring; **2 cycles/yr**: May & Sep) | Tier-1 (CORE A, CCF-A) | Broad systems software; right behind OSDI/SOSP |
| **NSDI** | USENIX (`usenix.org`) | Annual (May; ~Sep due) | Flagship (CORE A*) | Networked and distributed systems design, implementation, datacenter stacks |
| **FAST** | USENIX (`usenix.org`) | Annual (Feb; spring/fall cycles) | Flagship (CCF-A) | File systems, storage stacks, SSD/NVM, and I/O optimization |
| **SoCC** | ACM SIGOPS/SIGMOD (`dl.acm.org`) | Annual (Fall; 2 cycles/yr) | Strong Tier-2 (CCF-B) | Cloud infrastructure, scheduling, serverless, multi-tenancy |
| **Middleware** | ACM / IFIP (`dl.acm.org`) | Annual (Dec; 2 cycles/yr) | Strong Tier-2 (CORE A) | Distributed middleware, edge-cloud orchestration, pub/sub |
| **HotOS** | USENIX (`usenix.org`) | Biennial, odd yrs (May; ~Feb due; e.g. Feb 1, 2027) | Premier Workshop (CORE A) | Short 5-page position papers pitching bold new systems directions |

- *Related systems venues:* **USENIX Security** (`usenix.org`, OS/hardware/memory security), **VEE** (*Virtual Execution Environments*, CCF-B, `dl.acm.org`), **SYSTOR** (storage/systems, CCF-C, `dl.acm.org`), **APSys** (Asia-Pacific SIGOPS workshop for early-stage work, `dl.acm.org`).

### B. Computing Optimization (Architecture, Compilers, HPC & ML Systems)

- **Cross-Layer Hardware / Software Co-Design**: **ASPLOS** (`dl.acm.org`, **2 cycles/yr** in Apr & Sep; CORE A*, CCF-A) — flagship spanning ISA/accelerators, compilers, OS scheduling, power/thermal management, and memory hierarchies.
- **Computer Architecture**: **ISCA** (`dl.acm.org`), **MICRO** (`dl.acm.org`), **HPCA** (`ieeexplore.ieee.org`) — CORE A*, CCF-A "Big Three" for microarchitecture, accelerators, processing-in-memory, cache/DRAM hierarchies, and energy/thermal efficiency.
- **Compilers, Code Generation & Parallel Programming**:
  - **PLDI** (ACM SIGPLAN, `dl.acm.org`, CORE A*, CCF-A) — compiler optimizations, program analysis, language runtimes (**OOPSLA** / **POPL** for language design & formal semantics).
  - **PPoPP** (ACM SIGPLAN, `dl.acm.org`, CCF-A) — parallel programming models, GPU/heterogeneous kernels, concurrency, runtime scheduling.
  - **CGO** (IEEE/ACM, `dl.acm.org` / `ieeexplore.ieee.org`, CCF-B) — static/dynamic compilation, vectorization, binary optimization, ML compiler stacks.
  - **PACT** (`ieeexplore.ieee.org` / `dl.acm.org`, CCF-B) — intersection of parallel architectures and compilation.
- **High-Performance Computing & Performance Modeling**: **SC** (*Supercomputing*, CCF-A), **HPDC** (CCF-A), **ICS** (CCF-B), and **SIGMETRICS** (ACM, CCF-B, CSRankings flagship for scheduling theory & quantitative performance modeling).
- **ML / AI Systems Optimization**: **MLSys** (`proceedings.mlsys.org`, Annual May–June) — training/inference optimization, quantization, kernel fusion, serving systems. *(Top LLM/DNN systems papers also target **OSDI**, **SOSP**, **ASPLOS**, **EuroSys**, **NSDI**, and **NeurIPS/ICML/ICLR** systems tracks.)*

### C. Mobile, Ubiquitous, Wearable & Edge/Sensing Computing

| Venue | Sponsor & Search Site | Cadence / Model | Standing | Focus |
| :--- | :--- | :--- | :--- | :--- |
| **MobiCom** | ACM SIGMOBILE (`dl.acm.org`) | Annual (Fall; ~Sep due) | Flagship (CORE A*, CCF-A) | Mobile computing, wireless systems, RF sensing, edge intelligence |
| **MobiSys** | ACM SIGMOBILE (`dl.acm.org`) | Annual (June; ~Dec due) | Top-tier Systems *(CCF-B; peer to MobiCom in mobile systems)* | End-to-end mobile systems: on-device ML, energy/thermal management, mobile OS, AR/VR |
| **UbiComp / IMWUT** *(with **ISWC**)* | ACM (`dl.acm.org`) | Journal-first (**4 cycles/yr** via *IMWUT*; annual conf) | Flagship | Sensing, context-aware apps, human-centric mobile systems, health/wearables |
| **SenSys** *(merged w/ **IPSN** & **IoTDI**)* | ACM / IEEE (`dl.acm.org` / `ieeexplore.ieee.org`) | Annual (**2 cycles/yr**: ~Jul & Nov) | Flagship (CORE A*) | Embedded AI, low-power sensing systems, edge inference, cyber-physical deployments |
| **PerCom** | IEEE (`ieeexplore.ieee.org`) | Annual (March) | Tier-1 / Strong (ICORE A*, CCF-B) | Pervasive computing systems, middleware, mobile sensing, edge/ubiquitous apps |
| **HotMobile** | ACM SIGMOBILE (`dl.acm.org`) | Annual (Feb/Mar; ~Oct due) | Premier Workshop | Early-stage, provocative short papers in mobile systems (analogous to HotOS) |

- *Adjacent venues:* **RTSS**, **RTAS**, **EMSOFT** (real-time/embedded software); **SIGCOMM**, **CoNEXT**, **IMC** (mobile transport & measurement); **MobiHoc** (algorithmic/theoretical foundations of mobile networks).
- **Quick Routing Rule**: Pure OS/kernel/cluster/runtime → **OSDI, SOSP, ATC, EuroSys** (**FAST** storage, **NSDI** networked); SW+HW/compiler co-optimization → **ASPLOS, MLSys, CGO/PPoPP** (**ISCA/MICRO/HPCA** hardware-heavy); End-to-end mobile/edge AI → **MobiSys, MobiCom, SenSys, IMWUT/UbiComp**; Short early ideas → **HotOS, HotMobile**.

---

## 6. Source Tiering & Paywall Guardrails

1. **Source Tiers**:
   - **Primary-PeerReviewed**: Accepted main-track conference papers and peer-reviewed top journals. Distinguish *Oral/Spotlight/Best Paper* vs. *Poster/Findings/Workshop*.
   - **Primary-Preprint**: arXiv preprints, active/rejected OpenReview submissions, official lab technical reports. Always label explicitly as `[Preprint]` or `[OpenReview Under Review / Rejected]`.
   - **Secondary**: Official code repos, benchmark leaderboards, lab engineering blogs, survey summaries. Use for context and implementation signals, not as sole proof of empirical claims.
2. **Paywall Handling**:
   - For paywalled publishers (IEEE Xplore, AAAS Science Robotics, SAGE IJRR, Elsevier ScienceDirect, Springer, Wiley, Mary Ann Liebert, ACM DL), search legal OA mirrors first (arXiv `cs.RO`/`cs.OS`/`cs.DC`/`cs.AR`/`cs.PL`, OpenReview, `usenix.org`, `proceedings.mlsys.org`, `roboticsproceedings.org`, `proceedings.mlr.press`, CVF, ACL Anthology, author homepage PDFs, Semantic Scholar/OpenAlex OA URLs).
   - If only title/abstract is accessible, mark `reading_depth: abstract-only` in notes and citations, and **never** invent experimental tables or numbers.
