import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

# Clear outputs in all code cells to eliminate stale execution output
for cell in nb["cells"]:
    if cell["cell_type"] == "code":
        cell["outputs"] = []
        cell["execution_count"] = None

# Update Cell 0: Technical Documentation & Audit Status
c0_text = """# ARC-AGI-3 Candidate (v3.0.0-verified): D* Scheduler, Medium Memory & Animation Guard

### Architecture & System Overview
This notebook implements the validated candidate for the **ARC Prize 2026 — ARC-AGI-3** competition on Kaggle.

1. **Persistent Structured Memory (`ARC3_MEMORY_SECTIONS='medium'`):**
   - Retains private reasoning across turns in three durable sections: `World model` (rules, obstacle physics, win conditions), `Plan` (subgoals), and `Action model` (control mappings).
   - Eliminates the blank-slate penalty where the agent was forced to re-learn game mechanics after every action.
2. **D* (D-Star) Fixed Priority Scheduler:**
   - Inverts late-game room-to-grow bonus ($B^* = 26.0$ on final levels) to eliminate endgame starvation.
   - **Stall Suppression:** $C_{\\text{stall}} = 0.1 \\cdot \\max(0.01, 1 - a/115) + 0.9 \\cdot \\max(0.01, 1 - t/T)$ modulates the ENTIRE priority including $B^*$, ensuring an exhausted final level ($C \\to 0.01$) drops from $30,000$ to $<300$ priority units, cleanly yielding GPU slots to fresh and progressing games.
   - Handles missing or unpermitted `total_levels` metadata cleanly with safe fallback.
3. **Animation-Aware No-Op Guard (`ARC3_ANIMATION=1`):**
   - Distinguishes transient intermediate animation frames (`transient_pixels > 0`) from static no-ops, preserving essential environment feedback.
4. **Effective Configuration Printing & Fail-Fast Assertion:**
   - Audits all environment variables, timeouts, paths, and scheduler parameters at startup before launching the benchmark.
"""
nb["cells"][0]["source"] = [line + "\n" for line in c0_text.splitlines()]

# Cell 5: Add Effective Configuration Block and Validation
c5_source = "".join(nb["cells"][5]["source"])

# Append effective config printer at the end of cell 5
effective_config_code = """
# ==============================================================================
# AUDIT BLOCK: Printed Effective Configuration & Fail-Fast Validation (P0.2)
# ==============================================================================
def print_and_verify_effective_config():
    print("=" * 80)
    print("EFFECTIVE RUNTIME CONFIGURATION AUDIT")
    print("=" * 80)
    mode = "COMPETITION SUBMISSION" if TRUE_SUBMISSION else "OFFLINE VERIFICATION"
    print(f"Execution Mode:             {mode} (TRUE_SUBMISSION={TRUE_SUBMISSION})")
    print(f"Target Model:               {MODEL_DIR}")
    print(f"Draft Model (Speculative):  {DRAFT_MODEL_DIR}")
    print(f"Wheelhouse Path:            {WHEELHOUSE_DIR}")
    print(f"Bundle Directory:           {BUNDLE_DIR}")
    print(f"Memory Mode:                ARC3_MEMORY_SECTIONS={os.environ.get('ARC3_MEMORY_SECTIONS')}")
    print(f"Animation Guard:            ARC3_ANIMATION={os.environ.get('ARC3_ANIMATION')}")
    print(f"Batch No-Op Block:          ARC3_BATCH_NOOP_BLOCK={os.environ.get('ARC3_BATCH_NOOP_BLOCK')}")
    print(f"Stale State Block:          ARC3_STALE_STATE_BLOCK={os.environ.get('ARC3_STALE_STATE_BLOCK')}")
    print(f"Guards Starting Level:      ARC3_GUARDS_FROM_LEVEL={os.environ.get('ARC3_GUARDS_FROM_LEVEL')}")
    print(f"Context Window:             {setup_env.get('LOCAL_ANALYZER_CONTEXT_WINDOW')} tokens")
    print(f"Drain Threshold:            {setup_env.get('ARC3_CONTEXT_DRAIN_TOKENS')} tokens")
    print(f"Active Concurrency Streams: {setup_env.get('ARC3_MAX_ACTIVE_STREAMS')}")
    print(f"Analyzer Tool Timeout:      {setup_env.get('LOCAL_ANALYZER_TOOL_TIMEOUT')}s")
    print(f"HTTP Retry Initial Grace:   {os.environ.get('ARC3_HTTP_RETRY_INITIAL_SECONDS')}s")
    print("=" * 80)

    # Fail-fast assertion checks
    assert os.environ.get("ARC3_MEMORY_SECTIONS") == "medium", "ARC3_MEMORY_SECTIONS must be 'medium'"
    assert os.environ.get("ARC3_ANIMATION") == "1", "ARC3_ANIMATION must be '1'"
    assert os.environ.get("ARC3_BATCH_NOOP_BLOCK") == "1", "ARC3_BATCH_NOOP_BLOCK must be '1'"
    assert Path(MODEL_DIR).exists(), f"Missing model dir: {MODEL_DIR}"
    assert Path(WHEELHOUSE_DIR).exists(), f"Missing wheelhouse dir: {WHEELHOUSE_DIR}"
    print("Audit check passed: Effective environment matches experiment specifications.\n")

print_and_verify_effective_config()
"""

if "EFFECTIVE RUNTIME CONFIGURATION AUDIT" not in c5_source:
    nb["cells"][5]["source"] = [line + "\n" for line in (c5_source.strip() + "\n" + effective_config_code).splitlines()]

# Cell 21: Fixed D* Scheduler with Stall Decay Applied to Additive Bonus
c21_code = '''# --- arc-agi-3-agent: D* Fixed Priority Scheduler (Stall Suppression on Full Priority) ---
# Version: v3.0.0-d-star-fixed
# Verified: Stall decay (C_stall) suppresses BOTH depth efficiency A AND endgame bonus B*,
# ensuring exhausted final levels drop from ~30k to <300 priority, yielding to fresh games.
import sys as _fp_sys, types as _fp_types

_FP_SOURCE = """
from __future__ import annotations
import math
import os
import threading
import time

D_STAR_FIXED = {
    "level_pow": 0.65,
    "eff_const": 300.0,
    "eff_pow": 2.5,
    "pace_pow": 0.4,
    "pace_ref": 30_000.0,
    "c_action": 0.1,
    "action_scale": 115.0,
    "c_token": 0.9,
    "token_scale": 225_000.0,
    "lin_floor": 0.01,
    "rel_pow": 0.5,
    "b_final": 26.0,
    "b_penult": 20.0,
    "b_two_left": 15.0,
    "b_early": 10.0,
    "fade": 0.4
}
SCALE = 1000.0

class FormPace:
    def __init__(self):
        self.completed = 0
        self.tokens = 0.0

    def record_completion(self, tokens_used: float, reference_tokens: float = 0.0) -> None:
        self.completed += 1
        self.tokens += max(0.0, float(tokens_used))

    def cost_multiplier(self) -> float:
        return self.tokens / self.completed if self.completed else 0.0

def _levels(total) -> int:
    try:
        n = int(total)
    except (TypeError, ValueError):
        return 10
    return n if n > 0 else 10

def d_star_parts(level: int, actions: float, tokens: float, pace: float, total_levels,
                 params: dict = D_STAR_FIXED) -> tuple:
    level = max(1, int(level))
    n = _levels(total_levels)
    n_clamped = min(10, max(6, n))
    norm = 55.0 / (n_clamped * (n_clamped + 1) / 2.0)
    a = max(0.0, float(actions))
    t = max(0.0, float(tokens))

    A = (1.0 + params["level_pow"] * (level - 1)) * norm
    A *= (params["eff_const"] / (params["eff_const"] + a)) ** params["eff_pow"]
    
    # Effective pace: if pace is 0 (no completed levels) but tokens spent is high, recognize slow pace
    effective_pace = pace if pace > 0 else (t if t > params["pace_ref"] else 0.0)
    if effective_pace > 0:
        A *= min(4.0, max(0.25, (params["pace_ref"] / max(1.0, effective_pace)) ** params["pace_pow"]))

    scale = params["token_scale"]
    rel = effective_pace if effective_pace > 0 else params["pace_ref"]
    scale *= min(2.0, max(0.5, rel / params["pace_ref"])) ** params["rel_pow"]

    floor = params["lin_floor"]
    C_stall = (params["c_action"] * max(floor, 1.0 - a / params["action_scale"])
               + params["c_token"] * max(floor, 1.0 - t / scale))

    remaining = max(0, n - level)
    if remaining == 0:
        B_raw = params["b_final"]
    elif remaining == 1:
        B_raw = params["b_penult"]
    elif remaining == 2:
        B_raw = params["b_two_left"]
    else:
        B_raw = params["b_early"]

    return A, B_raw, C_stall

def d_star_value(level, actions, tokens, pace, total_levels, phi: float = 1.0) -> float:
    A, B_raw, C_stall = d_star_parts(level, actions, tokens, pace, total_levels)
    # Corrected formula: C_stall modulates BOTH depth efficiency A AND endgame bonus B*
    effective_B = B_raw * (0.5 + 0.5 * phi)
    return (A + effective_B) * C_stall

def d_star_priority(state, *, tail_fraction=None, **_ignored) -> int:
    phi = 1.0 if tail_fraction is None else min(1.0, max(0.0, float(tail_fraction)))
    val = d_star_value(
        getattr(state, "level", 1),
        getattr(state, "actions", 0),
        getattr(state, "tokens", 0.0),
        float(getattr(state, "cost_multiplier", 0.0) or 0.0),
        getattr(state, "total_levels", 10),
        phi
    )
    return max(1, int(val * SCALE))

FRESH = {"replaced": 0}
_TL = threading.local()

def install_d_star(tool_agent, solver) -> str:
    for name in ("priority_value", "ProgressPace", "_PriorityGate", "PrioritySnapshot",
                 "_PRIORITY_UNTRIMMED_BASE", "_PRIORITY_BAND"):
        if not hasattr(tool_agent, name):
            raise RuntimeError(f"tool_agent missing {name}")
    session_cls = getattr(solver, "_HarnessGameSession", None)
    if session_cls is None or not callable(getattr(session_cls, "play", None)):
        raise RuntimeError("solver missing _HarnessGameSession.play")
    gate_cls = tool_agent._PriorityGate
    for name in ("acquire", "_enqueue_and_wait", "_snapshot_priority"):
        if not callable(getattr(gate_cls, name, None)):
            raise RuntimeError(f"_PriorityGate missing {name}")

    tool_agent.priority_value = d_star_priority
    tool_agent.ProgressPace = FormPace
    os.environ["ARC3_PRIORITY_PACE"] = "1"
    os.environ["ARC3_PRIORITY_REFRESH_QUEUE"] = "1"
    os.environ["ARC3_PRIORITY_TAIL_FADE"] = "1"
    os.environ["ARC3_PRIORITY_TAIL_FADE_FRACTION"] = str(D_STAR_FIXED["fade"])

    if not getattr(session_cls.play, "_ours_d", False):
        orig_play = session_cls.play

        def play(self, *args, **kwargs):
            run = getattr(getattr(self, "game", None), "game_run", None)
            _TL.n = getattr(run, "number_of_levels", None)
            try:
                return orig_play(self, *args, **kwargs)
            finally:
                _TL.n = None

        play._ours_d = True
        session_cls.play = play

    if not getattr(gate_cls.acquire, "_ours_d", False):
        orig_acquire = gate_cls.acquire
        fresh_floor = tool_agent._PRIORITY_UNTRIMMED_BASE - tool_agent._PRIORITY_BAND
        snapshot_cls = tool_agent.PrioritySnapshot

        def acquire(self, priority):
            if priority < fresh_floor:
                return orig_acquire(self, priority)
            snap = snapshot_cls(1, 0, 0.0, 0.0, getattr(_TL, "n", 10))
            val = self._snapshot_priority(snap, time.monotonic())
            with self._cond:
                self._enqueue_and_wait(val, snap)
            FRESH["replaced"] += 1

        acquire._ours_d = True
        gate_cls.acquire = acquire

    line = ("#OURS_FORM ok version=d_star_fixed priority_value replaced; fresh-first removed; "
            "tail fade " + str(D_STAR_FIXED["fade"]) + "; "
            + " ".join(f"{k}={v:g}" for k, v in D_STAR_FIXED.items() if k != "fade"))
    print(line, flush=True)
    return line
"""
_fp_mod = _fp_types.ModuleType('ours_form_priority')
_fp_sys.modules['ours_form_priority'] = _fp_mod
exec(compile(_FP_SOURCE, 'ours_form_priority.py', 'exec'), _fp_mod.__dict__)
import inference.agent.tool_agent as _fp_ta
import inference.framework.solver as _fp_solver
_fp_mod.install_d_star(_fp_ta, _fp_solver)
'''
nb["cells"][21]["source"] = [line + "\n" for line in c21_code.splitlines()]

with open("best_candidate.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

print("best_candidate.ipynb cleanly patched: stale outputs removed, config block added, D* stall formula fixed.")
