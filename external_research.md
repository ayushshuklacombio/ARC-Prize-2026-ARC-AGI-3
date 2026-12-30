# External Research: ARC-AGI-3 Methods, Schedulers, and Inference Systems

**Date:** 2026-10-25  
**Topic:** Survey of Public ARC-AGI-3 Methods, Autonomous Agents, Trajectories, and Serving Optimizations

---

## 1. Landscape of ARC-AGI-3 Solutions

ARC-AGI-3 fundamentally differs from static ARC-AGI-1 and ARC-AGI-2 grid puzzles:
- **Interactive Open-World Environments:** The agent interacts through actions (`UP`, `DOWN`, `LEFT`, `RIGHT`, `SPACE`, `MOUSE`, etc.), receives streaming board states, and must discover game mechanics, goals, and win conditions dynamically.
- **Sparse Feedback & Permadeath:** Mistakes can trigger death or level resets. No natural-language instructions are provided.
- **Strict Execution Constraints:** 9-hour execution limit on a single Kaggle GPU notebook with internet access completely disabled during official evaluation.

### Key Public Solutions & Precedents

| Solution / Author | Primary Innovations | Strengths | Limitations | Feasibility in Current Stack |
|---|---|---|---|---|
| **Daniel Franzen (The ARChitects)** | SGLang Pennyroyal integration, Qwen3.8-Flash-Next W4A16 AutoRound, MTP draft model speculative decoding, AST function retention, HUD death ledger | Fastest offline inference (~136k context, 10 streams), robust sandbox security | Unconditional unstarted-game queue jump; static patience parameters; high variance | Core foundation already in use |
| **Tufa Labs (Duck Agent)** | Python interactive tool agent, ASCII grid rendering, history management, multi-call action bundling | Clean modular harness, intuitive tool syntax for LLMs | Prone to repeating no-ops when board doesn't visibly change; quadratic context growth | Bundled in current source |
| **Affectify / shiiin9 (Duck Plus Ours)** | Slot lottery scheduler, D′ priority formula, fresh-queue pricing | Improved allocation of GPU compute to high-yield games (+3.12 over Franzen LB) | Endgame starvation on final levels; rigid patience floor | D′ scheduler currently active |
| **Albu / Albucino** | FP8 PLE quantized MTP drafter checkpoints for Qwen3.8-Flash-Next | Enables 3-step speculative decoding with near-zero overhead | Requires matched tokenizer and hot-token map (FR-Spec) | Pinned in current configuration |
| **Mamy Ratsimbazafy / Gabriel Olympie** | SGLang SM120/SM89 turbo kernels, FlashInfer decode integration | Extreme prefill/decode throughput on modern Ada/Hopper architectures | Kernel compilation requires precise NVCC / PyTorch toolchain | Bundled inside Pennyroyal wheelhouse |

---

## 2. Deep Dive: Scheduling & Resource Allocation

In a 9-hour competition run with 110 games and only 10 concurrency slots:
- Average compute budget per game: $32,400\text{ s} \times 10\text{ slots} / 110 \approx 2,945\text{ slot-seconds}$ (~49 minutes per game).
- Easy games clear in 5–15 minutes.
- Impossible or deceptive games will happily consume 2+ hours if allowed.

### Mathematical Formulation Comparison

#### A. Franzen Original Scheduler
$$\text{Priority}_{\text{unstarted}} = 2,000,000 - \text{wait\_order}$$
$$\text{Priority}_{\text{active}} = \left(\frac{\ell}{N}\right) \cdot 1000 - \frac{t}{1000}$$
*Flaw:* All 110 games are forced to run once before any game can advance to level 2. Monopolizes initial 3+ hours on low-value exploration.

#### B. D′ Scheduler (Current Notebook)
$$\text{Priority} = A \cdot M \cdot C + B \cdot \phi$$
Where:
- $A = (1 + 0.5(\ell - 1)) \cdot \text{norm}(N) \cdot \left(\frac{300}{300 + a}\right)^{2.5}$
- $M = \text{clip}\left(\left(\frac{30,000}{p}\right)^{0.4}, 0.25, 4.0\right)$
- $C = 0.1 \cdot \max(0.1, 1 - a / 115) + 0.9 \cdot \max(0.1, 1 - t / T)$
- $T = 225,000 \cdot \text{clip}(p / 30,000, 0.5, 2.0)^{0.5}$
- $B = [b_0, 10, 14, 16]_{\min(\text{remaining}, 3)}$, with $b_0 = 8.0$ if $\ell \ge 4 \land \text{remaining} == 0$ else $0$
- $\phi = \text{clip}(\text{remaining\_time} / \text{tail\_window}, 0, 1)$

*Flaws identified in simulation:*
1. **Endgame Disincentive:** For Level 10 of 10, $B = 8.0 \Rightarrow B \cdot \phi = 8,000$. For Level 1, $B = 16.0 \Rightarrow B \cdot \phi = 16,000$. Early games receive double the room-to-grow bonus compared to games on the brink of complete victory!
2. **Artificial Floor on Stuck Games:** $C$ cannot drop below $0.10$. An exhausted Level 1 game that burned 250k tokens maintains priority $>16,040$, higher than an active Level 10 game ($13,615$).

#### C. D* (D-Star) Improved Scheduler (Proposed)
1. **Endgame Completion Multiplier ($B_{\text{endgame}}$):**
   $$B^* = \begin{cases} 
   26.0 & \text{if } \text{remaining} == 0 \text{ (Final Level!)} \\
   20.0 & \text{if } \text{remaining} == 1 \\
   15.0 & \text{if } \text{remaining} == 2 \\
   10.0 & \text{if } \text{remaining} \ge 3 
   \end{cases}$$
2. **Deep Stall Elimination:**
   Reduce the linear floor on $C$ from $0.10$ to $0.01$ and scale $B^*$ by $C$ for unstarted/Level 1 games once they burn $>50\text{k}$ tokens.
3. **Pace Cold-Start Estimation:**
   If $\text{completed} == 0$, use $\max(30,000, t)$ as the pseudo-pace once $t > 30,000$, ensuring early runaway games get throttled before monopolizing a slot.

---

## 3. World-Model Learning & Active Exploration Research

### Empirical Findings from Public Trajectories
1. **Action-Effect Hypothesis Testing:**
   - In successful agent runs, the agent emits an exploratory probe (e.g. single action or orthogonal pair `[UP, DOWN]`) and inspects `last_action_result["gameplay_changed"]` and `last_action_result["animation"]`.
   - When an action produces `gameplay_changed == False` and `transient_pixels == 0`, it is a hard spatial or rule barrier.
2. **Animation Signatures:**
   - Interactive games often communicate feedback via flashing borders, blinking sprites, or temporary damage effects that revert in the final frame.
   - Franzen's original code discarded these as no-ops.
   - The animation-aware guard (`ARC3_ANIMATION=1`, transient cell detection) captures this feedback, enabling the agent to detect rejected moves vs. interactive triggers.
3. **Code-as-Policies (AST Function Retention):**
   - Retaining verified Python navigation functions (`def pathfind(...)`, `def find_goal(...)`) across levels is dramatically more effective than carrying raw textual reasoning in context.
   - The framework upgrade in Cell 5 (sanitizing AST, inlining constants, stripping type annotations) prevents pickle/unpickle crashes across turns.

---

## 4. Public Assets, Licensing & Offline Packaging

| Asset | Public URL | Declared License | Redistribution Status | Kaggle Offline Mechanism |
|---|---|---|---|---|
| **Intel Qwen3.8-Flash-Next W4A16 AutoRound** | `https://huggingface.co/Intel/Qwen3.8-Flash-Next-W4A16-AutoRound` | Apache-2.0 | Publicly redistributable | Pinned Kaggle Model: `/kaggle/input/models/dfranzen/intel-qwen3.8-flash-next-w4a16-autoround` |
| **Albucino MTP Drafter** | `https://huggingface.co/albucino/Qwen3.8-Flash-Next-W4A16-FP8PLE` | Apache-2.0 | Publicly redistributable | Pinned Kaggle Model: `/kaggle/input/models/dfranzen/albucino-qwen3-8-flash-next-drafter` |
| **Pennyroyal SGLang v2.5.3** | `https://github.com/jpezzulli/sglang-rtxpro6000` | Apache-2.0 | Open Source | Pinned Kaggle Dataset: `/kaggle/input/datasets/dfranzen/pennyroyal-v253` |
| **TAAF Duck Bundle** | `https://github.com/Tufalabs/duck-harness` | MIT / Apache-2.0 | Open Source | Pinned Kaggle Dataset: `/kaggle/input/datasets/dfranzen/taaf-kaggle-source-bundle-copy` |
| **arc-agi Competition SDK** | Kaggle ARC Prize Competition Page | MIT | Official Competition Asset | Pinned Wheelhouse: `/kaggle/input/competitions/arc-prize-2026-arc-agi-3/arc_agi_3_wheels` |

All required assets are already pinned as Kaggle offline inputs and respect permissive open-source licenses (Apache-2.0 / MIT). No external network requests are executed during evaluation.
