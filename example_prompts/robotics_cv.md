Act as a Principal Robotics & Computer Vision Research Scientist. Conduct an exhaustive, evidence-backed technical investigation into **Computer Vision (CV) models, Vision-Language Models (VLMs), and Vision-Language-Action (VLA) models for robotic picking and grasping—covering both 1-hand (unimanual) and 2-hand (bimanual) embodiments**—published between **2024 and 2026**, with primary focus on **[OPTIONAL FOCUS: e.g., industrial random bin picking / warehouse fulfillment / deformable & transparent objects / dexterous handover / household manipulation]**.

### 1. Scope & Research Framing
- **Primary Objective:** Compare the three-tier perception-to-action stack (**Pure CV/3D Geometric Models**, **VLM-Grounded Modular Systems**, and **End-to-End VLA Foundation Models**) and map how real-world physical, material, workspace, and coordination bottlenecks are formalized into academic problem settings, hypotheses, and deployable architectures.
- **Embodiment Scope:** Explicitly separate and contrast **1-hand (unimanual)** picking (single arm, parallel-jaw/suction/single dexterous hand) from **2-hand (bimanual)** picking (dual-arm synchronized lifting, hold-and-pick/reorienting, dynamic handover, clutter clearing, and self-collision management).
- **Target Venues & Time Horizon:** Prioritize **2024–2026** papers, technical reports, and open-weight releases from CVPR, ICCV, ECCV, CoRL, RSS, ICRA, IROS, NeurIPS, ICLR, IEEE TPAMI, IJCV, T-RO, and RA-L. Cite pre-2024 work only as foundational baselines.
- **Target Depth:** Expert CV/robotics researcher level. Skip basic textbook definitions of camera intrinsics, forward/inverse kinematics, or transformers; focus on $SE(3)$ grasp representations, visual-spatial grounding interfaces, action tokenization vs. continuous flow/diffusion heads, dual-arm coordination mechanics, and real-world deployment trade-offs.

### 2. Required Analysis Sections

1. **Three-Tier Model Stack Comparison (Mandatory Table 1):**
   - Contrast **(a) Geometric CV / 6-DoF Grasp & Pose Models** (e.g., FoundationPose, SAM-6D, AnyGrasp, GraspGen-X, EconomicGrasp, GraspFoM), **(b) VLM-Grounded & Modular Hybrid Pipelines** (e.g., Grounding DINO/SAM + grasp planner, ReKep, OmniManip, VLBiMan), and **(c) End-to-End Imitation / VLA Foundation Models** (e.g., ACT, Diffusion Policy, Octo, OpenVLA, OpenVLA-OFT, π0 / π0-FAST / π0.5 / π0.7, RDT-1B, NVIDIA Isaac GR00T N1.6 / N1.7, GraspVLA, InternVLA-M1, MolmoAct 2, SmolVLA, Helix).
   - Columns: **Paradigm Tier**, **Input / Intermediate Representation**, **Action / Output Space**, **Instruction & Novel-Object Generalization**, **Typical Control Frequency & Latency**, **Data / Supervision Requirements**, **1-Hand vs. 2-Hand Readiness**, and **Representative 2024–2026 Models**.

2. **Taxonomy of Picking Problem Settings & Real-World Failure Modes (Mandatory Table 2):**
   - Identify 8–12 distinct operational problem settings where naive "detect → pick" or off-the-shelf single-arm pipelines fail (e.g., dense random bin picking under occlusion, orientation-constrained picking vs. "any stable grasp", transparent/reflective/dark-plastic depth collapse, cross-gripper & cross-embodiment transfer, bimanual collision-free coordination, dynamic RGB-only handover, deformable/non-rigid grasping, language-conditioned disambiguation in clutter, one-shot/few-shot adaptation to novel SKUs, high-throughput cycle-time budgets).
   - Columns: **Problem Setting (1-Hand / 2-Hand / Both)**, **Physical / Operational Failure Mode**, **Core Academic Hypothesis & Architectural Mechanism**, **Key Datasets / Benchmarks & Metrics**, and **Representative 2024–2026 Papers**.

3. **Unimanual (1-Hand) vs. Bimanual (2-Hand) Architectural & Algorithmic Analysis:**
   - Analyze precisely why single-arm VLAs and VLM-guided heuristics degrade when scaled naively to dual-arm picking: action-space dimensionality, inter-arm coordination coupling, symmetric vs. asymmetric (stabilize-and-grasp) roles, self-collision constraints, workspace reachability, and dynamic handover timing.
   - Contrast how specialized bimanual designs solve these bottlenecks—e.g., chunked CVAE ensembling (ACT), unified bimanual diffusion action spaces (RDT-1B), VLM-anchored atomic skill decomposition (VLBiMan), high-frequency flow-matching action experts (π0 / π0.5), state-relative DiT chunks with ego-video pretraining (GR00T N1.6 / N1.7), and RGB-only dynamic handover (DyDexHandover).
   - Highlight explicit trade-offs when choosing a **1-hand CV/VLA stack vs. a 2-hand stack** (extra DoF cost, teleoperation burden, human-in-the-loop fragility, and failure compounding).

4. **Representation, Action Head, Compute & Data Reality:**
   - Dissect key architectural axes across 2024–2026 systems:
     - **Perception & Geometry:** 2D RGB vs. RGB-D / depth normal grids / point clouds vs. multi-view wrist + third-person cameras vs. cross-view egocentric–exocentric alignment.
     - **Action Heads & Control Rates:** Discrete autoregressive tokens (OpenVLA) vs. parallel-decoded continuous chunks (OpenVLA-OFT) vs. DDPM/diffusion (Diffusion Policy, Octo, RDT-1B) vs. flow matching with multi-step chunks (π0, GraspVLA). Document chunk sizes, control frequency (Hz), and trade-offs between open-loop chunk smoothness and closed-loop reactivity.
     - **Training Data & Sim-to-Real:** Real teleoperation trajectories (Open X-Embodiment, BridgeData V2, DROID, LeRobot datasets) vs. billion-scale synthetic grasping & CoT pretraining (SynGrasp-1B, procedural gripper swept volumes, RoboTwin 2.0 domain randomization) vs. egocentric human video (EgoScale).
     - **Hardware & Fine-Tuning Footprints:** Contrast single consumer GPU (e.g., 24 GB VRAM) viability, LoRA vs. full fine-tuning memory floors, inference throughput, and edge deployability.

5. **Empirical Benchmarks, Evaluation Flaws & Saturation Audit:**
   - Separate **pure picking / industrial metrics** (grasp success rate, bin-clearing rate, cycles per hour [CPH], orientation accuracy, ROC false-positive vs. recall trade-offs, collision rates) from **policy benchmarks** (task completion rate, multi-seed/trial dispersion, rollout counts, control Hz).
   - Audit **benchmark saturation and cross-paper plumbing drift**: flag saturated suites (e.g., plain LIBERO), incompatible evaluation splits or code-plumbing gaps that shift identical checkpoints by large margins across papers, missing latency reporting for VLM/tracker preprocessing, and undisclosed human-in-the-loop interventions.
   - Recommend a **rigorous, saturation-resistant evaluation suite** covering both 1-hand and 2-hand picking (e.g., pairing RoboTwin 2.0, RoboCasa365, LIBERO-Plus / LIBERO-PRO, SimplerEnv, RoboEval, BEHAVIOR-1K, ManiSkill3, and standardized real-robot trial protocols).

6. **High-Leverage Open Problems & Paper Opportunities (2026+):**
   - Identify unresolved intersections suited for publishable Q1/top-conference work (e.g., hierarchical System 2 VLM reasoning + System 1 high-frequency geometric/tactile grasp control; closing the throughput gap between industrial 6-DoF bin pickers and slower VLM/VLA policies; eliminating tracker/segmentation fragility under heavy clutter; autonomous self-collision-safe bimanual picking of transparent/deformable objects without human-in-the-loop refinement; compositional generalization across unseen grippers and object materials).

### 3. Epistemic & Citation Standards
- **Primary Sources Only:** Anchor every architectural detail, parameter count, Hz figure, VRAM claim, and benchmark score in peer-reviewed papers, arXiv preprints, official model cards/technical reports, or open-source repositories with venue/year.
- **Fact vs. Claim Separation:** Explicitly separate real-robot, multi-trial empirical results from simulation-only scores, synthetic-material evaluations, or vendor marketing figures.
- **Data/Eval Parity Audit:** Whenever comparing scores across two papers (especially on LIBERO, SimplerEnv, or real-robot custom setups), flag differences in camera views, proprioception, cleaned vs. raw datasets, trial counts, and evaluation hardware. Note gaps explicitly rather than extrapolating.

### 4. Output Format
- Lead with **Table 1 (Three-Tier Stack Comparison)** and **Table 2 (Picking Problem Settings Taxonomy)**.
- Include a concise **1-Hand vs. 2-Hand System Design Matrix** summarizing when to select geometric CV, VLM-hybrid, or VLA stacks based on SKU novelty, material difficulty, task horizon, cycle-rate target, and GPU/data budget.
- Conclude with a **categorized, annotated bibliography of the 18–25 most influential 2024–2026 papers** grouped by: (1) Pure CV / 6-DoF Grasping & Pose, (2) VLM-Grounded & Modular Picking, (3) 1-Hand & Generalist VLAs, (4) Bimanual & Dexterous Manipulation/Handover, and (5) Benchmarks & Data Generators.