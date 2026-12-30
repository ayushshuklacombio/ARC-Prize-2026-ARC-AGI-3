# Failure Analysis & Mitigation Taxonomy: ARC-AGI-3 Autonomous Agents

**Date:** 2026-10-25  
**Subject:** Taxonomy of Recurring Failures in LLM-Based Interactive ARC Agents and Empirical Mitigations

---

## 1. Failure Taxonomy Matrix

| Failure ID | Failure Mode | Classification | Root Cause | Impact on Score | Empirical Mitigation & Verification |
|---|---|---|---|---|---|
| **F-01** | **Scheduler Endgame Starvation** | Scheduler / Algorithm | D′ formula adds $B = [8, 10, 14, 16]$ based on remaining levels. Final Level 10 gets $B=8$, while Level 1 gets $B=16$. | Severe (-3 to -5 pts). Games on level 9/10 stall while unstarted/stuck games monopolize slots. | **D\* Endgame Multiplier:** Invert bonus on late levels ($B^* = 26$ when remaining $=0$; $20$ when remaining $=1$). Verified in simulation (+4.4 solved games). |
| **F-02** | **Stuck Level-1 Monopolization** | Scheduler / Harness | Linear patience floor ($C \ge 0.10$). Deceptive/impossible games with 200+ actions maintain $>16,040$ priority. | Moderate (-2 pts). Wastes millions of tokens on intractable levels. | **Steep Stall Decay:** Reduce floor on $C$ to $0.01$ when $t > 1.2 \cdot T$. D-star drops stuck game priority to $<3,000$, yielding slot to solvable games. |
| **F-03** | **False Positive No-Op Classification** | Observation / Harness | Actions with transient effects (blinking cursor, damage flash, sound trigger) restore original board on final frame. | Moderate (-1.5 pts). Agent falsely concludes action has no effect; stops valid interaction paths. | **Animation-Aware Guard:** Track transient cells across intermediate frames (`transient_pixels > 0`). Disables false no-op halt. Verified in unit tests. |
| **F-04** | **Pace Cold-Start Blindness** | Scheduler / Memory | `ProgressPace.cost_multiplier()` returns $0.0$ when completed levels $=0$, falling back to static 30k ref. | Moderate (-1.2 pts). Slow Level 1 games are treated as fast until they clear Level 1. | **Cold-Start Dynamic Pace:** Use $\max(30\text{k}, t)$ when $t > 30\text{k}$ on Level 1 to downweight runaway token consumption immediately. |
| **F-05** | **Sandbox Type Annotation Crashes** | Environment / Sandbox | Model writes modern Python typing (`list[int] | None`, `def fn[T](...)`), failing AST extraction during function retention. | Low/Moderate (-0.8 pts). Triggers sandbox crashes or unhandled exceptions across turns. | **AST Sanitizer & Stripper:** Applied in Cell 5: `_strip_annotations` removes type annotations and inlines safe constants. |
| **F-06** | **Infinite Sandbox Stalls (Tool Loops)** | Inference / Sandbox | Agent enters tight computation loop inside Python snippet without yielding or calling environment. | High (Causes game timeout). Consumes 900s analyzer timeout. | **IPC-Safe Soft Timeout:** Signal-based timer (`SIGALRM` / `setitimer`) raises `SandboxSoftTimeoutError` at 30s while preserving partial stdout. |
| **F-07** | **HUD Timer Hash Poisoning** | Memory / Harness | Ticking timer in HUD border makes every state hash unique, bypassing death ledger. | Severe. Agent repeatedly executes fatal moves because state hashes appear different. | **Interior State Cropping:** Death ledger and no-op guards hash only interior coordinates (`_interior_state_hash`), excluding border HUD. |
| **F-08** | **Premature Context Eviction Cache Thrashing** | Inference / Memory | Trimming messages too aggressively destroys KV cache prefix, triggering massive prefill overhead in SGLang. | High (slows inference by 3x). | **Chunked Radix Caching:** Cache retention with `ARC3_CONTEXT_DRAIN_TOKENS=58k` and `ARC3_HISTORY_TURN_DRAIN=30`, aligning handovers with prefix eviction. |
| **F-09** | **Kaggle Inactivity Timeout on Slow Startup** | Infrastructure / Deploy | Kaggle cancels notebook if no notebook cell or gateway action is recorded for 15+ minutes while SGLang compiles CUDA graphs. | Fatal (Notebook killed by Kaggle). | **Warmup Action & Async Gateway Wait:** `ARC3_WARMUP_ACTION_GAMES=1` fires an immediate dummy environment reset before model weights finish loading. |
| **F-10** | **Missing Submission Parquet Output on Error** | Submission / Deploy | If solver raises unhandled exception, `submission.parquet` is not generated, resulting in submission error. | Fatal (Zero score). | **Try-Finally Parquet Guarantee:** Ensured `submission.parquet` writing is wrapped in robust completion blocks. |

---

## 2. Priority of Mitigations

$$\text{ROI} = \frac{\Delta\text{Expected Score}}{\text{Implementation Risk} \times \text{Compute Cost}}$$

1. **Top Priority (Implemented in Best Candidate):**
   - **F-01 (Endgame Bonus):** High $\Delta$Score (+2.5 to +4 pts), Zero Risk (pure scheduler parameterization).
   - **F-02 (Patience Floor Lowering):** High $\Delta$Score (+1.5 to +2 pts), Low Risk.
   - **F-03 (Animation-Aware Guard):** Medium $\Delta$Score (+1 pt), Zero Risk (verified passing on all unit tests).
   - **F-04 (Pace Cold-Start):** Medium $\Delta$Score (+0.8 pt), Low Risk.
   - **F-09 (Kaggle Warmup Action):** Prevents run cancellation, mandatory for offline compliance.
