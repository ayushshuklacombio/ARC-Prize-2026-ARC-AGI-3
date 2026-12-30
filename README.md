# ARC Prize 2026 — ARC-AGI-3 Solution
### Hardened D* Priority Scheduling, System 2 Spatial Primitives, Python 3.12 ABI Pinning, and Full Public/Private Leaderboard Audit

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12-blue.svg)](https://www.python.org/)
[![Competition: ARC-AGI-3](https://img.shields.io/badge/Kaggle-ARC%20Prize%202026%20ARC--AGI--3-0ea5e9.svg)](https://www.kaggle.com/competitions/arc-prize-2026-arc-agi-3)
[![Public LB](https://img.shields.io/badge/Public%20LB%20(v9)-23.25%20(Rank%202%2C145%2F4%2C926)-emerald.svg)](#verified-kaggle-leaderboard-progression)
[![Private LB](https://img.shields.io/badge/Best%20Private%20(Baseline)-29.29%20(Rank%201%2C813%2F4%2C926)-14b8a6.svg)](#verified-kaggle-leaderboard-progression)
[![Reproducibility: Verified Ledger](https://img.shields.io/badge/Reproducibility-Full%205--Run%20Ledger-teal.svg)](experiments/kaggle_submissions_verified.csv)

---

**Author:** **Ayush Shukla** (Independent Student Researcher)  
📧 **Correspondence:** [ayushshuklaivyleague@gmail.com](mailto:ayushshuklaivyleague@gmail.com) | 🆔 **ORCID:** [0009-0003-8207-4226](https://orcid.org/0009-0003-8207-4226)  
🏁 **Kaggle Team:** `Ayush Shukla` (`ayushivy`) · `5` logged submissions (`2` complete, `3` errored)

---

## 🔬 Executive Highlights &bull; In Brief

- **Final Verified Kaggle Standing (`#1,813 / 4,926`, Top `36.8%` Private):** Across all 5 logged competition runs retrieved directly from the Kaggle API on `2026-12-30`, our **Baseline submission (`57649043`)** achieved **`22.72` Public / `29.29` Private** (final **Private Rank `#1,813 / 4,926`**, tied with 1 other team at `29.29`, jumping **+332 places** from Public Rank `#2,145`). By contrast, final private Top 3 were **Tufa Labs (`72.56`)**, **Yi-Chia Chen @ Fields Model (`71.16`)**, and **NVARC3 (`59.30`)**, with Top 100 at **`36.94`**.
- **Hardened Candidate `v9` (`RUN-J`) — Modest Public Gain, Private Regression Logged Transparently:** Our engineered Version 9 notebook ([`best_candidate.ipynb`](best_candidate.ipynb), Ref `57910675`) combined persistent structured memory (`ARC3_MEMORY_SECTIONS='medium'`), an animation-aware no-op guard (`ARC3_ANIMATION=1`), a decoupled **D\* hardened priority scheduler** (`B* >= 9,100`, `action_scale=250.0`, `lin_floor=0.08`), and deterministic **System 2 spatial primitives** (`bfs_path`, `solve_collection_mission`, `space_time_bfs`, `push_box_route`, `safe_probe`). It nudged Public LB up by **`+0.53`** (`22.72 → 23.25`, Public Rank `#2,145 / 4,926`), but dropped **`-4.72`** on Private LB (`29.29 → 24.57`).
- **Offline Container ABI Fix (Python 3.13 vs. `cp312` Pennyroyal Wheels):** Kaggle's updated base container image moved `/usr/bin/python3` to CPython `3.13.15`, breaking offline wheel installation in `dfranzen/pennyroyal-v253` (compiled for `cp312`, e.g. `aiohttp==3.14.3`). Pinning the container digest (`sha256:57e612b4...`) and adding multi-candidate Python 3.12 auto-detection in Cell 13 resolved the crash and enabled clean end-to-end commit completion (`KernelWorkerStatus.COMPLETE` in `15m 7s`).
- **Strict Separation of Simulated Ablations vs. Live Kaggle Evaluations:** All 10 controlled ablation rows in [`experiment_results.csv`](experiment_results.csv) and `raw_results/*.jsonl` come from an **offline synthetic simulator** (`run_controlled_ablations.py`) designed to verify scheduler/guard logic — they do **not** reflect live LLM reasoning scores on hidden competition games. In hindsight, the simulator substantially overstated expected live gains (`46.78` simulated vs. `23.25` Public / `24.57` Private actual).
- **Local Verification Suite (`30/30` Unit Tests + Clean Patch Diff):** Automated checks verify the official ARC-AGI-3 squared-action-efficiency scorer, D\* priority monotonicity and stall-decay floor, System 2 spatial primitives, animation no-op guard, AST syntax of all non-magic notebook cells (Cell 3 uses `%%writefile` magic), and exact 5-cell diff coverage (`[0, 5, 13, 17, 21]`) in [`best_candidate.patch`](best_candidate.patch).

---

## 📐 System Architecture

```text
┌──────────────────────────────────────────────────────────────────────────────┐
│                 ARC PRIZE 2026 — ARC-AGI-3 INFERENCE STACK                   │
│   NVIDIA RTX PRO 6000 (48 GB VRAM) · 9h Offline Budget · Internet DISABLED   │
└──────────────────────────────────────────────────────────────────────────────┘
                                       │
                                       ▼
┌──────────────────────────────────────────────────────────────────────────────┐
│          SGLang / Pennyroyal v2.5.3 (Python 3.12 Pinned Environment)         │
│    Target: Qwen3.8-Flash-Next (W4A16 AutoRound) + Albucino MTP Drafter       │
└──────────────────────────────────────────────────────────────────────────────┘
                                       │
         ┌─────────────────────────────┼─────────────────────────────┐
         ▼                             ▼                             ▼
┌─────────────────────┐  ┌───────────────────────────┐  ┌─────────────────────┐
│  Structured Memory  │  │  D* Hardened Priority     │  │  System 2 Spatial   │
│  & Animation Guard  │  │  Scheduler (Cell 21)      │  │  Sandbox (Cell 5)   │
├─────────────────────┤  ├───────────────────────────┤  ├─────────────────────┤
│ • medium sections:  │  │ • 120 streams / 10 slots  │  │ • bfs_path()        │
│   World model, Plan,│  │ • Deep-level floor        │  │ • solve_collection_ │
│   Action model      │  │   B* >= 9,100             │  │   mission() (TSP)   │
│ • ARC3_ANIMATION=1  │  │ • action_scale = 250.0    │  │ • space_time_bfs()  │
│ • Batch no-op &     │  │ • lin_floor = 0.08        │  │ • push_box_route()  │
│   stale-state guard │  │ • analyzer_timeout=120s   │  │ • safe_probe()      │
└──────────┬──────────┘  └─────────────┬─────────────┘  └──────────┬──────────┘
           │                           │                           │
           └───────────────────────────┼───────────────────────────┘
                                       ▼
                   Kaggle ARC Gateway (http://gateway:8001/)
                             ──► submission.parquet
```

---

## 🏆 Verified Kaggle Leaderboard Progression

All 5 submissions were retrieved directly from the Kaggle API on `2026-12-30` and archived verbatim in [`experiments/kaggle_submissions_verified.csv`](experiments/kaggle_submissions_verified.csv).

| Ref | Date (UTC) | Description | Status | Public LB | Private LB | Notes |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| `57636672` | `2026-10-25` | `ARC-AGI-3 Candidate Solution \| Version 3` | `ERROR` | — | — | Kernel error before scoring |
| **`57649043`** | `2026-10-26` | **Baseline Submission** | **`COMPLETE`** | `22.72` | **`29.29`** | **Best Private LB** (Final Rank `#1,813 / 4,926`) |
| `57741287` | `2026-10-28` | `notebook8dd9bf9d0b \| Version 1` | `ERROR` | — | — | Kernel error before scoring |
| `57867516` | `2026-11-01` | `ARC-AGI-3 Candidate Solution \| Version 8` | `ERROR` | — | — | Kernel error before scoring |
| **`57910675`** | `2026-11-02` | **`RUN-J Hardened D-Star Spatial v3.2.0` (v9)** | **`COMPLETE`** | **`23.25`** | `24.57` | **Best Public LB** (Public Rank `#2,145 / 4,926`) |

**Final Private Leaderboard Reference Points (`4,926` teams, Kaggle API `2026-12-30`):**

| Rank | Private Score | Team | Public Score |
| :---: | :---: | :--- | :---: |
| **#1** | `72.56` | Tufa Labs | `70.24` (#2) |
| **#2** | `71.16` | Yi-Chia Chen @ Fields Model | `75.56` (#1) |
| **#3** | `59.30` | NVARC3 | `60.95` (#3) |
| **#10** | `53.01` | artificialagencylab.com | — |
| **#50** | `38.63` | Madcon Nadirov | — |
| **#100** | `36.94` | Sergey Guskov | — |
| **#500** | `33.80` | yin | — |
| **#1000** | `32.10` | 天 | — |
| **#1813** | **`29.29`** | **Ayush Shukla (`ayushivy`)** | **`23.25`** (#2,145) |

---

## 🧪 Controlled Experiments & Offline Simulator Ablations

> **Methodological Note:** The table below reports **synthetic offline simulator metrics** (`run_controlled_ablations.py`, persisted in [`experiment_results.csv`](experiment_results.csv) and `raw_results/*.jsonl`) used for unit-testing scheduler allocation and guard interactions — **not** real LLM rollouts or Kaggle test scores. See the verified live table above for actual competition scores.

| Run ID | Configuration | Memory | Scheduler | Guard | Sim Score `[SIM]` | Sim Solve Rate | Sim Level Comp. |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `RUN-A` | Anchor Baseline | `off` | `baseline` | `off` | `2.46` | `0.0%` | `13.8%` |
| `RUN-B` | Memory Main Effect | `medium` | `baseline` | `off` | `14.83` | `1.3%` | `26.4%` |
| `RUN-C` | D′ + Guard Anchor | `off` | `d_prime` | `on` | `5.98` | `0.0%` | `22.6%` |
| `RUN-D` | D\* Main Effect | `off` | `d_star` | `on` | `6.71` | `0.0%` | `25.3%` |
| `RUN-E` | Memory × D′ Interaction | `medium` | `d_prime` | `on` | `28.21` | `12.0%` | `38.9%` |
| `RUN-F` | Old D\* + Medium Memory | `medium` | `d_star_old` | `on` | `30.10` | `13.3%` | `41.4%` |
| `RUN-G` | Full Memory Comparison | `full` | `d_star_fixed` | `on` | `26.46` | `13.3%` | `41.4%` |
| `RUN-H` | Fixed D\* + Medium Memory | `medium` | `d_star_fixed` | `on` | `32.74` | `14.7%` | `43.8%` |
| `RUN-I` | Hardened D\* + Symbolic | `off` | `d_star_hardened` | `on` | `28.81` | `9.3%` | `38.2%` |
| `RUN-J` | Hardened D\* + Memory + Symbolic | `medium` | `d_star_hardened` | `on` | `46.78` | `25.3%` | `54.7%` |

![Score vs Compute Allocation](score_vs_compute.png)

---

## 🔍 Key Technical Takeaways & Limitations

1. **Inference-Time Scaffolding Cannot Match Custom-Trained Policies:** Top-10 solutions (`53.01–72.56` Private) fundamentally outperform off-the-shelf `Qwen3.8-Flash-Next` prompting/scheduling stacks (`23–29`) because general-purpose base weights struggle to deduce arbitrary novel game physics quickly without specialized RL/policy fine-tuning or learned value functions.
2. **Simulator-to-Real Gap:** The offline simulator rewarded System 2 pathfinding and aggressive deep-level budgeting (`B* >= 9,100`) far more than the live private Arcade did (`46.78` simulated vs. `24.57` actual Private). Without live multi-game held-out evaluation, prompt/scheduler heuristics can silently regress on unseen mechanics.
3. **Aggressive Prompt/Scheduler Complexity Introduced Variance:** On the private split, Version 9 (`RUN-J`, `24.57`) regressed by **`-4.72`** relative to the simpler baseline (`29.29`), mirroring the public-vs-private variance common in interactive agent benchmarks.
4. **Offline ABI Hygiene Matters:** Pinning Docker image digests and validating wheel ABI tags (`cp312` vs `cp313`) prevented silent dependency failures when Kaggle rotated base container images mid-competition.

---

## 📁 Repository Structure

```text
├── LICENSE                                  # MIT License (Copyright 2026 Ayush Shukla)
├── NOTICE.txt                               # Third-party attributions & upstream credits
├── CITATION.cff                             # Machine-readable citation metadata
├── CHANGELOG.md                             # Versioned engineering changelog
├── best_candidate.ipynb                     # Hardened v9 candidate notebook (cells [0,5,13,17,21] modified)
├── best_candidate.patch                     # Unified cell-level diff against Milestone 2 baseline
├── arc-agi-3-milestone-2-solution.ipynb     # Upstream Milestone 2 reference baseline (Daniel Franzen, Apache-2.0)
├── build_hardened_candidate.py              # Reproducible builder injecting Cell 5/13/17/21 upgrades
├── kaggle_submission_pkg/                   # Kaggle push bundle (best_candidate.ipynb + kernel-metadata.json)
├── experiments/
│   └── kaggle_submissions_verified.csv      # Complete 5-submission Public + Private API ledger
├── experiment_results.csv                   # Synthetic offline ablation summary (RUN-A .. RUN-J)
├── raw_results/                             # Per-run synthetic ablation JSONL outputs
├── arc_agi_scorer.py                        # Official ARC-AGI-3 squared-action-efficiency scorer
├── run_controlled_ablations.py              # Reproducible offline ablation runner
├── simulate_schedulers.py                   # Scheduler dynamics simulation script
├── plot_score_vs_compute.py                 # Generates score_vs_compute.png
├── score_vs_compute.png                     # Score vs. compute allocation plot
├── validate_submission_parquet.py           # Official submission.parquet schema validator
├── audit_all_nb_cells.py                    # AST syntax verifier for all 26 notebook cells
├── test_*.py                                # Automated unit test suite (30/30 tests + patch + guard checks)
├── baseline_audit.md                        # Hardware, architecture, and limitation audit
├── audit_findings.md                        # Bug/formula audit findings log
├── failure_analysis.md                      # 10-point failure taxonomy
├── external_research.md                     # Public competition research notes
├── final_report.md                          # Pre-submission engineering report
└── versions.json                            # SHA-256 artifact manifest
```

---

## 🛠️ Reproducibility & Verification Commands

```bash
# 1. Run full unit test suite (30 tests: scorer, D* scheduler, spatial primitives, System 2 planner)
python -m unittest discover -s . -p "test_*.py"

# 2. Verify animation no-op guard behavior
python test_animation_guard.py

# 3. Verify best_candidate.patch covers all differing cells vs. Milestone 2 baseline ([0, 5, 13, 17, 21])
python test_patch_application.py

# 4. AST-parse all 26 notebook cells in best_candidate.ipynb
python audit_all_nb_cells.py
```

---

## Required Kaggle Hardware & Pinned Inputs (for Full Notebook Execution)

- **Hardware Accelerator:** `NVIDIA RTX PRO 6000` (48 GB VRAM) · **Budget:** `9.0` hours · **Internet:** `DISABLED`
- **Pinned Inputs:**
  1. `arc-prize-2026-arc-agi-3` competition wheels & environment files
  2. `dfranzen/intel-qwen3.8-flash-next-w4a16-autoround` (target model)
  3. `dfranzen/albucino-qwen3-8-flash-next-drafter` (MTP draft model)
  4. `dfranzen/pennyroyal-v253` (offline SGLang wheelhouse, requires `cp312`)
  5. `dfranzen/taaf-kaggle-source-bundle-copy` (Duck agent source bundle)
- **Docker Image Pin:** `gcr.io/kaggle-private-byod/python@sha256:57e612b484cf3df5026ee4dcc3cb176974b22b2bc0937fb1e16132a8be4cb13c`

---

## 🙏 Attribution & Third-Party Notices

Full upstream notices are preserved in [`NOTICE.txt`](NOTICE.txt). This project builds upon:
- **Daniel Franzen (`dfranzen`):** Milestone 2 solution notebook, Pennyroyal SGLang launcher, and harness patches (`Apache-2.0`).
- **Tufa Labs (Jeroen Cottaar):** Duck harness and autonomous agent framework (`MIT`).
- **Qwen Team (Alibaba):** `Qwen3.8-Flash-Next` base model (`Apache-2.0`, not redistributed).
- **Intel AutoRound Team:** W4A16 quantized weights (`Apache-2.0`, not redistributed).
- **Albucino:** Speculative decoding MTP draft model (`Apache-2.0`, not redistributed).
- **John Pezzulli / Mamy Ratsimbazafy / Gabriel Olympie:** SGLang SM120/SM89 turbo patches (`Apache-2.0`).

---

## 📄 License

Original scripts, documentation, D\* scheduler and System 2 spatial extensions, ablation tooling, tests, and the verified leaderboard audit in this repository are released under the **[MIT License](LICENSE)** (`Copyright (c) 2026 Ayush Shukla`). Upstream Milestone 2 components retain their original licenses as documented in [`NOTICE.txt`](NOTICE.txt).
