# Baseline Audit: ARC-AGI-3 Milestone 2 Solution with D′ Scheduling and Animation Guard

**Date:** 2026-10-25  
**Audited Artifact:** `arc-agi-3-milestone-2-solution.ipynb` (1,197,922 bytes, 26 cells)  
**Backup Snapshot:** `backup/arc-agi-3-milestone-2-solution.orig.ipynb`  
**Base Lineage:** Daniel Franzen's ARC-AGI-3 Milestone 2 Solution + Tufa Labs Duck Harness (commit `7652836`) + Qwen3.8-Flash-Next (Intel AutoRound W4A16) + Albucino MTP Draft Model + Pennyroyal SGLang v2.5.3 + D′ Priority Scheduling + Animation-Aware No-Op Patch.

---

## 1. System & Architecture Map

The existing solution is an autonomous agent pipeline optimized for interactive abstract reasoning in the ARC-AGI-3 benchmark under Kaggle's offline evaluation constraints.

```
                +-------------------------------------------------------------+
                |                    Kaggle Evaluator                         |
                |  (Arcade Gateway http://gateway:8001/ or Bundled Offline)    |
                +-----------------------------+-------------------------------+
                                              | Environment state / frames
                                              v
                +-------------------------------------------------------------+
                |                    TAAF / Duck Harness                      |
                | - Action normalization & coordinates                        |
                | - Death ledger (interior state hash)                        |
                | - Animation-aware no-op guard & stale state latch           |
                | - History turn pruning & context eviction                   |
                +-----------------------------+-------------------------------+
                                              | Observation / Tool Context
                                              v
                +-------------------------------------------------------------+
                |                    ToolAgent & Sandbox                      |
                | - Sandboxed Python execution (`python_tool_sandbox.py`)     |
                | - Persistent game functions & AST sanitizer                 |
                | - Multimodal view injection (ASCII + diff / grid images)    |
                | - Request prompt builder & thinking parser                  |
                +-----------------------------+-------------------------------+
                                              | HTTP / OpenAI-compatible v1
                                              v
+-------------------------------------------------------------------------------------------+
|                          SGLang Inference Server (Pennyroyal v2.5.3)                      |
| - Target Model: Qwen3.8-Flash-Next (AutoRound INT4 W4A16, 136k context)                   |
| - Drafter Model: Albucino Qwen3.8-Flash-Next-W4A16-FP8PLE (NEXTN Speculative Decoding)   |
| - KV-Cache: FP8 E4M3 (96% VRAM static allocation, Chunked Prefill 8192)                  |
| - CUDA Graphs: max decode batch size 10, FlashInfer autotuned decode backend              |
+-------------------------------------------------------------------------------------------+
                                              ^
                                              | Gate Handover & Scheduling
+-------------------------------------------------------------------------------------------+
|                            D′ Priority Slot Scheduler                                     |
| - Priority formula: priority = A · M · C + B · φ                                          |
| - 10 concurrent active game slots out of 110 competition environments                     |
| - Priority re-evaluated upon context trim (history eviction boundary)                    |
| - Fresh unstarted games priced by formula (no unconditional queue jumping)                |
+-------------------------------------------------------------------------------------------+
```

### Detailed Pipeline Flow:
1. **Observation Input:**
   Game environments are queried via the ARC-AGI Arcade API (`arc_agi.Arcade`). Each step provides a state containing grid matrices, available actions, level index, and frame sequences.
   Visual context is converted to:
   - Formatted ASCII representations of current and previous grids.
   - Multimodal diff images (`ARC3_DIFF_IMAGE=1`) and gameover diff images upscaled 10x with PIL.
   - Intermediate animation frames collapsed and summarized (`transient_pixels`, bounding boxes).
2. **Model Serving:**
   Served via Pennyroyal (SGLang v2.5.3) on `127.0.0.1:8001/v1`. The target model is Qwen3.8-Flash-Next W4A16 AutoRound, paired with an MTP draft model using NEXTN speculative decoding (3 steps, accept threshold single=1.0, acc=1.0, FR-Spec 64k token map).
3. **Action Selection:**
   The agent writes executable Python snippets in an interactive sandbox. The snippet calls `action(actions)` (batch or single). Tools execute against the environment and return structured payloads.
4. **Harness Tracking:**
   Tracks level completions, step counts, token usage, fatal board states (stored in a death ledger by interior state hash), and no-op repetitions.
5. **D′ Scheduling:**
   Prioritizes games dynamically across 10 active execution slots. When an active game hits a context trim (at 150 assistant turns or 58k drain tokens), it calls `gate.handover()` to re-price itself and yield to the highest-priority waiting game.
6. **Animation-Aware Guard:**
   Prevents false no-op classifications when intermediate transient frames occurred, even if the final grid returned to its previous state.

---

## 2. Resource & Dependency Inventory

| Asset Name | Source / Path | License | Offline Status | Role in Solution | Hardware Requirements |
|---|---|---|---|---|---|
| **Pennyroyal SGLang** | `/kaggle/input/datasets/dfranzen/pennyroyal-v253` | Apache-2.0 | Pinned wheelhouse | Inference server | Linux x86_64, CUDA 12.8+, NVIDIA GPU (Ada/Hopper/Blackwell) |
| **Qwen3.8-Flash-Next (AutoRound)** | `/kaggle/input/models/dfranzen/intel-qwen3.8-flash-next-w4a16-autoround` | Apache-2.0 / Qwen License | Pinned Kaggle Model | Primary reasoning & coding LLM | ~22GB VRAM (INT4 weights + FP8 KV cache) |
| **Albucino Drafter** | `/kaggle/input/models/dfranzen/albucino-qwen3-8-flash-next-drafter` | Apache-2.0 / Qwen License | Pinned Kaggle Model | Speculative decoding draft model | ~3GB VRAM |
| **TAAF Source Bundle** | `/kaggle/input/datasets/dfranzen/taaf-kaggle-source-bundle-copy` | Apache-2.0 / MIT | Pinned Dataset | Duck agent & harness core | Python 3.10+ |
| **arc-agi SDK** | `/kaggle/input/competitions/arc-prize-2026-arc-agi-3/arc_agi_3_wheels` | MIT / Apache-2.0 | Competition Wheelhouse | Environment & Arcade interface | Python 3.10+ |

---

## 3. Historical Baseline Performance

| Configuration / Submission | Recorded Score | Environment / Conditions | Notes |
|---|---|---|---|
| Daniel Franzen Milestone 2 (Official LB) | **27.89** | Kaggle GPU (RTX 6000 Ada), 9h run | Original scheduler, unconditional fresh-game queue |
| Daniel Franzen Milestone 2 (Peak Notebook) | **31.47** | Kaggle GPU (RTX 6000 Ada), 9h run | Lucky variance run on identical code |
| Daniel Franzen Unchanged Resubmission | **27.62** | Kaggle GPU (RTX 6000 Ada), 9h run | Demonstrates high evaluation noise (~3.85 pt spread) |
| **D′ Baseline (Version 2, 2026-10-12)** | **30.74** | Kaggle GPU (RTX 6000 Ada), 9h run | D′ priority formula + fresh-queue bypass removal |
| Animation-Aware Patch (Isolated) | *Unscored on LB* | Save & Run (5 min demo) | Validated in unit simulation, unmeasured on 9h LB |

---

## 4. Hardware and Environment Audit

### Kaggle Execution Target
- **Target GPU:** NVIDIA RTX 6000 Ada (48 GB VRAM, sm_89).
- **Execution Limit:** 9.0 hours (32,400 seconds).
- **Network Mode:** Internet disabled during official evaluation rerun.
- **Python Runtime:** Python 3.10 / 3.12 within Kaggle container.

### Local Development Environment
- **Host OS:** Windows 11 (AMD64), Python 3.13.9.
- **Host Hardware:** 16 GB Physical RAM, No local NVIDIA GPU (`nvidia-smi` unavailable).
- **Implication:** Heavy SGLang CUDA inference cannot execute natively on this Windows workstation without CUDA; full inference must run on Kaggle GPU. All algorithmic logic, scheduling simulations, AST patch verification, harness unit testing, and JSON notebook builds can and must be validated locally.

---

## 5. Identified Architectural Bottlenecks & Limitations

1. **Endgame Starvation in D′ Scheduler:**
   - In D′, `remaining = max(0, n - level)`.
   - On the final level (`level == n`, e.g. Level 10 of 10), `remaining == 0`, which sets `B_raw = b0 = 8.0`.
   - On Level 1, `remaining = 9 >= 3`, which sets `B_raw = 16.0`.
   - Because `B_raw · φ` is added to priority, unstarted and early Level 1 games receive +16,000 priority, while a game on Level 10 (one level away from a full game solve) receives only +8,000.
   - For the first 60% of the 9-hour run (`φ = 1.0`), difficult or deceptive Level 1 games outcompete games on Levels 8, 9, and 10 for execution slots!
2. **Artificial Floor on Stuck Games:**
   - In D′, the patience factor `C = 0.1 · max(0.1, 1 - a/115) + 0.9 · max(0.1, 1 - t/T)`.
   - `C` is clamped to a floor of `0.10`.
   - Consequently, even after burning 200 actions and 300,000 tokens on an impossible Level 1 puzzle, an exhausted game retains priority `~16,043`, still higher than a Level 10 game (`13,615`).
3. **Pace Cold-Start Blindness:**
   - When a game has completed zero levels (`completed == 0`), `ProgressPace.cost_multiplier()` returns `0.0`.
   - The scheduler falls back to `pace_ref = 30,000` tokens, failing to recognize when an early game is severely exceeding normal token budgets until it finishes a level.
4. **Context Eviction Lock-In:**
   - Handover only occurs when `_context_was_trimmed` is True (triggered at 150 assistant turns or 58k drain tokens). If an agent loop does not hit turn drain or token drain, it monopolizes the slot regardless of intermediate priority drops.
5. **Evaluation Noise & Variance:**
   - Re-running the identical code yields scores from 27.62 to 31.47 (Δ = 3.85). Any claimed improvement must be tested across multiple simulation seeds or controlled development suites.

---

## 6. Official Eligibility & Compliance Audit

### Minor Eligibility (Age < 18)
- **Official Rule:** Participants must be at least 18 years old or the age of majority in their jurisdiction, *"unless otherwise agreed to by Competition Sponsor and appropriate parental/guardian consents have been obtained by Competition Sponsor"*.
- **Action Required:** Because the user is under 18, prize eligibility requires direct submission of a signed parental/guardian consent form to the ARC Prize competition sponsor prior to prize distribution.
- **Integrity Rule:** The assistant must not submit registration documents, contact sponsors, or claim age majority on behalf of the user.
