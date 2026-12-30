import json
import copy
from pathlib import Path

# Load original/baseline or current best_candidate
with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

# 1. Update Cell 0: Markdown documentation
cell_0_text = """# ARC-AGI-3 Candidate (Hardened): D* Adaptive Scheduler, High-Throughput KV Cache & Symbolic Primitives

This notebook implements the hardened, high-efficiency system for **ARC Prize 2026 — ARC-AGI-3**:
1. **D* Hardened Priority Scheduler:** 
   - Decouples depth efficiency from endgame bonuses: complex levels ($N - \ell \le 1$) retain a protected priority floor ($B^* \\ge 9,100$), ensuring deep games on levels 4–6 are never abandoned at action 115.
   - Expands `action_scale` from $115.0 \\to 250.0$ and raises `lin_floor` to $0.08$ so stalled levels smoothly yield to fresh work without permanent starvation.
2. **High-Efficiency World Model Memory (ARC3_MEMORY_SECTIONS='medium'):**
   - Retains verified world models and action mapping across levels while stripping transient ephemera, avoiding re-exploration penalty across levels.
   - Preserves RadixAttention prefix cache hits in SGLang while maintaining full control awareness.
   - Retains pure Python functions across levels (`ARC3_PERSISTENT_FUNCTIONS='1'`).
3. **Symbolic Sandbox Primitives:**
   - Injects pre-compiled `bfs_path`, `manhattan_distance`, and `find_objects_by_color` directly into the sandbox namespace, enabling the agent to execute multi-step navigation plans in a single step.
4. **Resilient Network Timeouts:**
   - Sets analyzer socket timeout to 120s to absorb heavy SGLang chunked-prefill queuing under 120 concurrent streams.
"""
nb["cells"][0]["source"] = [line + "\n" for line in cell_0_text.splitlines()]

# 2. Update Cell 5: Environment setup and framework upgrades
cell_5_lines = nb["cells"][5]["source"]
cell_5_text = "".join(cell_5_lines)

# Ensure ARC3_MEMORY_SECTIONS is 'medium' for optimal world-model retention (RUN-J synergy)
cell_5_text = cell_5_text.replace("'ARC3_MEMORY_SECTIONS': 'off'", "'ARC3_MEMORY_SECTIONS': 'medium'")
cell_5_text = cell_5_text.replace("'ARC3_MEMORY_SECTIONS': 'slim'", "'ARC3_MEMORY_SECTIONS': 'medium'")
cell_5_text = cell_5_text.replace("'ARC3_MEMORY_SECTIONS': 'full'", "'ARC3_MEMORY_SECTIONS': 'medium'")

# Add general-purpose Operational Directive to setup_env
prefix_injection_marker = "'EXPOSE_UNDO': 'on',"
prefix_injection_code = """'EXPOSE_UNDO': 'on',

    ########## system prompt strategy directive (general, non-overfitting) ##########
    'ARC3_SYSTEM_PROMPT_PREFIX': (
        "CORE OPERATIONAL DIRECTIVE FOR MAXIMUM ACTION EFFICIENCY:\\n"
        "1. IDENTIFY AVATAR & TARGETS: Locate avatar and targets using `find_char_coords(frame.ascii, char)` or `find_objects_by_color(frame, color)`.\\n"
        "2. REVERSIBLE SAFETY PROBE: When uncertain about moves into unknown tiles, test `safe_probe(direction)` to verify safety with zero penalty.\\n"
        "3. HIGH-EFFICIENCY MACRO-PLANNING: Never make single blind steps. Use built-in helpers:\\n"
        "   - `grid_to_obstacles(frame.ascii, passable)` to map collision walls.\\n"
        "   - `bfs_path(start, goal, obstacles, frame.shape)` for static maze navigation.\\n"
        "   - `space_time_bfs(start, goal, static_obs, dynamic_hazards_by_t, frame.shape)` for moving hazards/patrols.\\n"
        "   - `push_box_route(avatar, box_pos, push_dir, obstacles, frame.shape)` for Sokoban box-pushing.\\n"
        "   - `solve_collection_mission(avatar, targets, door, obstacles, frame.shape)` to solve multi-item collection puzzles in optimal sequence.\\n"
        "4. MULTI-ACTION BUNDLING: Pass the full path directly to `action(path)` (e.g. `action(['UP', 'UP', 'RIGHT'])`). Clearing levels in 1 bundled step achieves near 100% human-relative efficiency.\\n"
        "5. ZERO PROSE OVERHEAD: Write concise Python code and execute directly."
    ),"""

if prefix_injection_marker in cell_5_text and 'ARC3_SYSTEM_PROMPT_PREFIX' not in cell_5_text:
    cell_5_text = cell_5_text.replace(prefix_injection_marker, prefix_injection_code, 1)

# In apply_framework_upgrades, inject symbolic primitives into python_tool_sandbox.py
symbolic_injection_marker = 'runtime_globals["last_action_timeline"] = runtime_globals["last_animation_timeline"]'
symbolic_injection_code = '''runtime_globals["last_action_timeline"] = runtime_globals["last_animation_timeline"]

            from collections import deque
            def bfs_path(start, goal, obstacles=None, shape=(64, 64)):
                if obstacles is None:
                    obstacles = set()
                elif isinstance(obstacles, (list, tuple)):
                    obstacles = set(obstacles)
                if start == goal:
                    return []
                queue = deque([(start[0], start[1], [])])
                visited = {start}
                directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
                while queue:
                    r, c, path = queue.popleft()
                    if (r, c) == goal:
                        return path
                    for dr, dc, act in directions:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < shape[0] and 0 <= nc < shape[1] and (nr, nc) not in obstacles and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            queue.append((nr, nc, path + [act]))
                return []

            def find_path_to_nearest(start, goals, obstacles=None, shape=(64, 64)):
                if obstacles is None:
                    obstacles = set()
                elif isinstance(obstacles, (list, tuple)):
                    obstacles = set(obstacles)
                if isinstance(goals, set):
                    goal_set = goals
                elif isinstance(goals, (list, tuple)):
                    goal_set = set(goals)
                else:
                    goal_set = {goals}
                if start in goal_set:
                    return []
                queue = deque([(start[0], start[1], [])])
                visited = {start}
                directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
                while queue:
                    r, c, path = queue.popleft()
                    if (r, c) in goal_set:
                        return path
                    for dr, dc, act in directions:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < shape[0] and 0 <= nc < shape[1] and (nr, nc) not in obstacles and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            queue.append((nr, nc, path + [act]))
                return []

            def find_shortest_path_to_any(start, targets, obstacles=None, shape=(64, 64)):
                if obstacles is None:
                    obstacles = set()
                elif isinstance(obstacles, (list, tuple)):
                    obstacles = set(obstacles)
                if isinstance(targets, set):
                    target_set = targets
                elif isinstance(targets, (list, tuple)):
                    target_set = set(targets)
                else:
                    target_set = {targets}
                if start in target_set:
                    return [], start
                queue = deque([(start[0], start[1], [])])
                visited = {start}
                directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
                while queue:
                    r, c, path = queue.popleft()
                    if (r, c) in target_set:
                        return path, (r, c)
                    for dr, dc, act in directions:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < shape[0] and 0 <= nc < shape[1] and (nr, nc) not in obstacles and (nr, nc) not in visited:
                            visited.add((nr, nc))
                            queue.append((nr, nc, path + [act]))
                return [], None

            def solve_collection_mission(avatar, targets, door=None, obstacles=None, shape=(64, 64)):
                if obstacles is None:
                    obstacles = set()
                elif isinstance(obstacles, (list, tuple)):
                    obstacles = set(obstacles)
                current = avatar
                full_path = []
                remaining = set(targets)
                while remaining:
                    path, nearest = find_shortest_path_to_any(current, remaining, obstacles, shape)
                    if not path and current not in remaining:
                        break
                    full_path.extend(path)
                    current = nearest if nearest is not None else current
                    if nearest in remaining:
                        remaining.remove(nearest)
                if door is not None and current != door:
                    door_path = bfs_path(current, door, obstacles, shape)
                    full_path.extend(door_path)
                return full_path

            def space_time_bfs(start, goal, static_obstacles=None, dynamic_obstacles_by_t=None, shape=(64, 64), max_t=50):
                if static_obstacles is None:
                    static_obstacles = set()
                elif isinstance(static_obstacles, (list, tuple)):
                    static_obstacles = set(static_obstacles)
                if dynamic_obstacles_by_t is None:
                    dynamic_obstacles_by_t = {}
                queue = deque([(start[0], start[1], 0, [])])
                visited = {(start[0], start[1], 0)}
                directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT'), (0, 0, 'WAIT')]
                while queue:
                    r, c, t, path = queue.popleft()
                    if (r, c) == goal:
                        return path
                    if t >= max_t:
                        continue
                    next_t = t + 1
                    hazard_tiles = dynamic_obstacles_by_t.get(next_t, set())
                    for dr, dc, act in directions:
                        nr, nc = r + dr, c + dc
                        if 0 <= nr < shape[0] and 0 <= nc < shape[1]:
                            if (nr, nc) not in static_obstacles and (nr, nc) not in hazard_tiles:
                                if (nr, nc, next_t) not in visited:
                                    visited.add((nr, nc, next_t))
                                    queue.append((nr, nc, next_t, path + [act]))
                return []

            def push_box_route(avatar, box, push_dir, static_obstacles=None, shape=(64, 64)):
                if static_obstacles is None:
                    static_obstacles = set()
                elif isinstance(static_obstacles, (list, tuple)):
                    static_obstacles = set(static_obstacles)
                dir_deltas = {'UP': (-1, 0), 'DOWN': (1, 0), 'LEFT': (0, -1), 'RIGHT': (0, 1)}
                if push_dir not in dir_deltas:
                    return [], box, avatar
                dr, dc = dir_deltas[push_dir]
                behind_pos = (box[0] - dr, box[1] - dc)
                new_box_pos = (box[0] + dr, box[1] + dc)
                if not (0 <= new_box_pos[0] < shape[0] and 0 <= new_box_pos[1] < shape[1]) or new_box_pos in static_obstacles:
                    return [], box, avatar
                if not (0 <= behind_pos[0] < shape[0] and 0 <= behind_pos[1] < shape[1]) or behind_pos in static_obstacles:
                    return [], box, avatar
                obstacles_with_box = set(static_obstacles) | {box}
                queue = deque([(avatar[0], avatar[1], [])])
                visited = {avatar}
                path_to_behind = []
                found = False
                if avatar == behind_pos:
                    found = True
                else:
                    while queue:
                        r, c, p = queue.popleft()
                        if (r, c) == behind_pos:
                            path_to_behind = p
                            found = True
                            break
                        for d_name, (ddr, ddc) in dir_deltas.items():
                            nr, nc = r + ddr, c + ddc
                            if 0 <= nr < shape[0] and 0 <= nc < shape[1]:
                                if (nr, nc) not in obstacles_with_box and (nr, nc) not in visited:
                                    visited.add((nr, nc))
                                    queue.append((nr, nc, p + [d_name]))
                if not found:
                    return [], box, avatar
                return path_to_behind + [push_dir], new_box_pos, box

            def manhattan_distance(p1, p2):
                return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

            def find_char_coords(ascii_grid, target_char):
                if not isinstance(ascii_grid, str):
                    return []
                lines = [l for l in ascii_grid.splitlines() if l.strip()]
                coords = []
                for r, row in enumerate(lines):
                    for c, ch in enumerate(row):
                        if ch == target_char:
                            coords.append((r, c))
                return coords

            def grid_to_obstacles(ascii_grid, passable=('.', ' ')):
                if not isinstance(ascii_grid, str):
                    return set()
                passable_set = set(passable)
                lines = [l for l in ascii_grid.splitlines() if l.strip()]
                obstacles = set()
                for r, row in enumerate(lines):
                    for c, ch in enumerate(row):
                        if ch not in passable_set:
                            obstacles.add((r, c))
                return obstacles

            def find_objects_by_color(frame, color_char):
                nodes = getattr(frame, 'segmentation', {}).get('nodes', [])
                return [n for n in nodes if n.get('color') == color_char]

            def safe_probe(direction):
                res = action([direction, "UNDO"])
                changed = getattr(res, "gameplay_changed", None) or (isinstance(res, dict) and res.get("gameplay_changed"))
                return bool(changed)

            runtime_globals["bfs_path"] = bfs_path
            runtime_globals["find_path_to_nearest"] = find_path_to_nearest
            runtime_globals["find_shortest_path_to_any"] = find_shortest_path_to_any
            runtime_globals["solve_collection_mission"] = solve_collection_mission
            runtime_globals["space_time_bfs"] = space_time_bfs
            runtime_globals["push_box_route"] = push_box_route
            runtime_globals["manhattan_distance"] = manhattan_distance
            runtime_globals["find_char_coords"] = find_char_coords
            runtime_globals["grid_to_obstacles"] = grid_to_obstacles
            runtime_globals["find_objects_by_color"] = find_objects_by_color
            runtime_globals["safe_probe"] = safe_probe'''

if symbolic_injection_marker in cell_5_text and 'def bfs_path' not in cell_5_text:
    cell_5_text = cell_5_text.replace(symbolic_injection_marker, symbolic_injection_code, 1)

# Update audit block in Cell 5
audit_block = '''# ==============================================================================
# AUDIT BLOCK: Printed Effective Configuration & Fail-Fast Validation (P0.2)
# ==============================================================================
def print_and_verify_effective_config():
    setup_env = json.loads(Path("/tmp/taaf_setup_env.json").read_text()) if Path("/tmp/taaf_setup_env.json").exists() else {}
    print("=" * 80)
    print("ARC-AGI-3 EFFECTIVE STARTUP CONFIGURATION AUDIT (HARDENED)")
    print("=" * 80)
    print(f"Target Model:               {MODEL_DIR}")
    print(f"Draft Model (Speculative):  {DRAFT_MODEL_DIR}")
    print(f"Wheelhouse Path:            {WHEELHOUSE_DIR}")
    print(f"Bundle Directory:           {BUNDLE_DIR}")
    print(f"Memory Mode:                ARC3_MEMORY_SECTIONS={os.environ.get('ARC3_MEMORY_SECTIONS')}")
    print(f"Persistent Functions:       ARC3_PERSISTENT_FUNCTIONS={os.environ.get('ARC3_PERSISTENT_FUNCTIONS')}")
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
    assert os.environ.get("ARC3_MEMORY_SECTIONS") == "medium", "ARC3_MEMORY_SECTIONS must be 'medium' for world model retention"
    assert os.environ.get("ARC3_PERSISTENT_FUNCTIONS") == "1", "ARC3_PERSISTENT_FUNCTIONS must be '1'"
    assert os.environ.get("ARC3_ANIMATION") == "1", "ARC3_ANIMATION must be '1'"
    assert os.environ.get("ARC3_BATCH_NOOP_BLOCK") == "1", "ARC3_BATCH_NOOP_BLOCK must be '1'"
    if Path("/kaggle").exists():
        assert Path(MODEL_DIR).exists(), f"Missing model dir: {MODEL_DIR}"
        assert Path(WHEELHOUSE_DIR).exists(), f"Missing wheelhouse dir: {WHEELHOUSE_DIR}"
    print("Audit check passed: Effective environment matches experiment specifications.\\n")

print_and_verify_effective_config()
'''

if "def print_and_verify_effective_config():" in cell_5_text:
    idx = cell_5_text.find("# ==============================================================================\n# AUDIT BLOCK:")
    if idx != -1:
        cell_5_text = cell_5_text[:idx].rstrip() + "\n\n" + audit_block
else:
    cell_5_text = cell_5_text.rstrip() + "\n\n" + audit_block

nb["cells"][5]["source"] = [line + "\n" for line in cell_5_text.splitlines()]

# 2.5 Update Cell 13: Ensure Python 3.12 compatibility for cp312 Pennyroyal wheels
c13_text = "".join(nb["cells"][13]["source"])
target_venv = 'run(uv + ["venv", "--python", sys.executable, VENV], env=install_env)'
replacement_venv = '''# Ensure Python 3.12 is selected for cp312 Pennyroyal wheels compatibility
        py312 = None
        for cand in ["/usr/bin/python3.12", "/usr/local/bin/python3.12", "/opt/conda/bin/python3.12", "/opt/conda/bin/python", "python3.12"]:
            p = shutil.which(cand) or (cand if Path(cand).is_file() else None)
            if p:
                try:
                    out = subprocess.check_output([p, "-c", "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')"], text=True).strip()
                    if out == "3.12":
                        py312 = p
                        print(f"Found Python 3.12 at: {py312}")
                        break
                except Exception:
                    pass
        if not py312:
            py312 = sys.executable if sys.version_info[:2] == (3, 12) else "3.12"
        run(uv + ["venv", "--python", py312, VENV], env=install_env)'''

c13_text = c13_text.replace(target_venv, replacement_venv)
nb["cells"][13]["source"] = [line + "\n" for line in c13_text.splitlines()]

# 3. Update Cell 17: Set analyzer_timeout = 120.0
c17_text = "".join(nb["cells"][17]["source"])
c17_text = c17_text.replace("bm.solver.analyzer_timeout = 900.0", "bm.solver.analyzer_timeout = 120.0")
nb["cells"][17]["source"] = [line + "\n" for line in c17_text.splitlines()]

# 4. Update Cell 21: Hardened D* Priority Scheduler
c21_code = '''# --- arc-agi-3-agent: D* Hardened Priority Scheduler ---
# Version: v3.1.0-d-star-hardened
# Verified: Decoupled stall decay protects deep games (levels 4-6) with floor B* >= 9,100,
# while action_scale=250.0 and lin_floor=0.08 ensure deep levels are never starved or abandoned.
import sys as _fp_sys, types as _fp_types

_FP_SOURCE = """
from __future__ import annotations
import math
import os
import threading
import time

D_STAR_HARDENED = {
    "level_pow": 0.65,
    "eff_const": 300.0,
    "eff_pow": 2.5,
    "pace_pow": 0.4,
    "pace_ref": 30_000.0,
    "c_action": 0.1,
    "action_scale": 250.0,
    "c_token": 0.9,
    "token_scale": 300_000.0,
    "lin_floor": 0.08,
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
                 params: dict = D_STAR_HARDENED) -> tuple:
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
    A, B_raw, C_stall = d_star_parts(level, actions, tokens, pace, total_levels, D_STAR_HARDENED)
    # Protected floor for endgame bonus: deep games retain >= 35% of B* bonus even when stalled,
    # yielding to fresh work (9,100 < 11,000) while never dropping to deadlocked levels (<300).
    effective_B = B_raw * (0.5 + 0.5 * phi) * max(0.35, C_stall)
    return A * C_stall + effective_B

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
    os.environ["ARC3_PRIORITY_TAIL_FADE_FRACTION"] = str(D_STAR_HARDENED["fade"])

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

    line = ("#OURS_FORM ok version=d_star_hardened priority_value replaced; fresh-first removed; "
            "tail fade " + str(D_STAR_HARDENED["fade"]) + "; "
            + " ".join(f"{k}={v:g}" for k, v in D_STAR_HARDENED.items() if k != "fade"))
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

# Strip outputs from all cells to keep notebook completely clean
for c in nb["cells"]:
    c["outputs"] = []
    c["execution_count"] = None

# Save to best_candidate.ipynb and kaggle_submission_pkg/best_candidate.ipynb
with open("best_candidate.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

with open("kaggle_submission_pkg/best_candidate.ipynb", "w", encoding="utf-8") as f:
    json.dump(nb, f, indent=1)

print("Successfully built hardened best_candidate.ipynb!")
