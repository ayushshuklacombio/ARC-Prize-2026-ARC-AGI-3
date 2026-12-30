import math
import unittest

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

def _levels(total):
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
    # The stall factor C_stall directly modulates the full priority including endgame bonus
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

class DummyState:
    def __init__(self, level, actions, tokens, cost_multiplier=0.0, total_levels=10):
        self.level = level
        self.actions = actions
        self.tokens = tokens
        self.cost_multiplier = cost_multiplier
        self.total_levels = total_levels

class TestSchedulerComprehensive(unittest.TestCase):
    def test_fresh_vs_active_progressing(self):
        fresh = DummyState(1, 0, 0, 0.0, 10)
        active_l2 = DummyState(2, 5, 5000, 20000.0, 10)
        p_fresh = d_star_priority(fresh, tail_fraction=1.0)
        p_active = d_star_priority(active_l2, tail_fraction=1.0)
        self.assertGreater(p_active, p_fresh, "Active level 2 progressing should outrank fresh unstarted game")
        self.assertAlmostEqual(p_fresh, 11000, delta=100)

    def test_progressing_final_level_vs_stalled_final_level(self):
        progressing_final = DummyState(10, 10, 15000, 20000.0, 10)
        stalled_final = DummyState(10, 180, 400000, 20000.0, 10)
        p_prog = d_star_priority(progressing_final, tail_fraction=1.0)
        p_stall = d_star_priority(stalled_final, tail_fraction=1.0)
        self.assertGreater(p_prog, 25000, "Progressing final level should have very high priority")
        self.assertLess(p_stall, 500, "Stalled final level MUST drop below 500 priority units")
        self.assertGreater(p_prog, p_stall * 50, "Progressing should beat stalled by at least 50x")

    def test_stalled_final_level_yields_to_fresh_game(self):
        fresh = DummyState(1, 0, 0, 0.0, 10)
        stalled_final = DummyState(10, 180, 400000, 20000.0, 10)
        p_fresh = d_star_priority(fresh, tail_fraction=1.0)
        p_stall = d_star_priority(stalled_final, tail_fraction=1.0)
        self.assertGreater(p_fresh, p_stall, "Stalled final level MUST yield slot to fresh game")
        self.assertLess(p_stall, 1000, "Stalled final level must be under 1,000 units")

    def test_progressing_early_vs_stalled_early(self):
        early_prog = DummyState(2, 8, 8000, 25000.0, 10)
        early_stalled = DummyState(2, 140, 300000, 25000.0, 10)
        p_prog = d_star_priority(early_prog, tail_fraction=1.0)
        p_stall = d_star_priority(early_stalled, tail_fraction=1.0)
        self.assertGreater(p_prog, p_stall * 10, "Early progressing must beat early stalled by >10x")

    def test_low_action_high_progress_vs_high_action_no_progress(self):
        low_action_l5 = DummyState(5, 12, 15000, 18000.0, 10)
        high_action_l1 = DummyState(1, 95, 180000, 0.0, 10)
        p_l5 = d_star_priority(low_action_l5, tail_fraction=1.0)
        p_l1 = d_star_priority(high_action_l1, tail_fraction=1.0)
        self.assertGreater(p_l5, p_l1 * 2.5, "Low-action high-progress level 5 must decisively beat high-action level 1")

    def test_tail_boundary_behavior(self):
        final_l = DummyState(10, 10, 10000, 20000.0, 10)
        p_tail_1 = d_star_priority(final_l, tail_fraction=1.0)
        p_tail_0 = d_star_priority(final_l, tail_fraction=0.0)
        self.assertGreater(p_tail_0, 10000, "At tail boundary (phi=0), active final level must retain strong priority")
        self.assertLessEqual(p_tail_0, p_tail_1, "Priority at phi=0 should be lower than or equal to phi=1")

    def test_total_levels_metadata_handling(self):
        valid_6 = DummyState(6, 5, 5000, 20000.0, 6)
        valid_10 = DummyState(10, 5, 5000, 20000.0, 10)
        none_levels = DummyState(2, 5, 5000, 20000.0, None)
        invalid_levels = DummyState(2, 5, 5000, 20000.0, "invalid")
        
        p6 = d_star_priority(valid_6, tail_fraction=1.0)
        p10 = d_star_priority(valid_10, tail_fraction=1.0)
        p_none = d_star_priority(none_levels, tail_fraction=1.0)
        p_inv = d_star_priority(invalid_levels, tail_fraction=1.0)
        
        self.assertGreater(p6, 0)
        self.assertGreater(p10, 0)
        self.assertEqual(p_none, p_inv, "None and invalid total levels should cleanly resolve to default 10 without error")

    def test_extreme_inputs_safety(self):
        extreme_stuck = DummyState(10, 10000, 5000000.0, 100000.0, 10)
        p_extreme = d_star_priority(extreme_stuck, tail_fraction=0.0)
        self.assertGreaterEqual(p_extreme, 1, "Extreme inputs must never drop below floor of 1 unit")
        self.assertFalse(math.isnan(p_extreme), "Priority must never be NaN")
        self.assertFalse(math.isinf(p_extreme), "Priority must never be Inf")

    def test_queue_simulation_no_deadlock_and_starvation(self):
        # 110 games, 10 slots
        states = [DummyState(1, 0, 0, 0.0, 10) for _ in range(110)]
        slot_history = []
        for turn in range(50):
            prios = [d_star_priority(s, tail_fraction=max(0.0, 1.0 - turn/50.0)) for s in states]
            top_10 = sorted(range(110), key=lambda i: prios[i], reverse=True)[:10]
            self.assertEqual(len(top_10), 10, "Queue must always fill 10 active slots")
            slot_history.extend(top_10)
            # Step the top 10
            for idx in top_10:
                states[idx].actions += 2
                states[idx].tokens += 4000
                if states[idx].actions > 120 and turn < 35:
                    # simulate stuck game: actions increase without level advancing
                    pass
                elif states[idx].actions > 20 and states[idx].level < states[idx].total_levels:
                    # level clear
                    states[idx].level += 1
                    states[idx].actions = 0
                    states[idx].tokens = 0
        
        unique_games_served = len(set(slot_history))
        self.assertGreaterEqual(unique_games_served, 30, f"Expected >= 30 distinct games served, got {unique_games_served}")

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

def d_star_hardened_value(level, actions, tokens, pace, total_levels, phi: float = 1.0) -> float:
    A, B_raw, C_stall = d_star_parts(level, actions, tokens, pace, total_levels, D_STAR_HARDENED)
    effective_B = B_raw * (0.5 + 0.5 * phi) * max(0.35, C_stall)
    return A * C_stall + effective_B

def d_star_hardened_priority(state, *, tail_fraction=None, **_ignored) -> int:
    phi = 1.0 if tail_fraction is None else min(1.0, max(0.0, float(tail_fraction)))
    val = d_star_hardened_value(
        getattr(state, "level", 1),
        getattr(state, "actions", 0),
        getattr(state, "tokens", 0.0),
        float(getattr(state, "cost_multiplier", 0.0) or 0.0),
        getattr(state, "total_levels", 10),
        phi
    )
    return max(1, int(val * SCALE))

class TestHardenedScheduler(unittest.TestCase):
    def test_hardened_fresh_vs_active(self):
        fresh = DummyState(1, 0, 0, 0.0, 10)
        active_l2 = DummyState(2, 5, 5000, 20000.0, 10)
        p_fresh = d_star_hardened_priority(fresh, tail_fraction=1.0)
        p_active = d_star_hardened_priority(active_l2, tail_fraction=1.0)
        self.assertGreater(p_active, p_fresh)

    def test_hardened_stalled_yields_to_fresh(self):
        fresh = DummyState(1, 0, 0, 0.0, 10)
        stalled_final = DummyState(10, 300, 500000, 20000.0, 10)
        p_fresh = d_star_hardened_priority(fresh, tail_fraction=1.0)
        p_stall = d_star_hardened_priority(stalled_final, tail_fraction=1.0)
        self.assertGreater(p_fresh, p_stall, "Hardened stalled final level (9,100) must yield to fresh game (11,000)")

    def test_hardened_deep_level_protection(self):
        # A deep game on level 9 with 150 actions should not be dumped to <300 units
        deep_game = DummyState(9, 150, 250000, 20000.0, 10)
        p_deep = d_star_hardened_priority(deep_game, tail_fraction=1.0)
        self.assertGreater(p_deep, 7000, "Deep game should retain protected priority floor >= 7,000 units")

if __name__ == "__main__":
    unittest.main()
