import unittest
from arc_agi_scorer import compute_level_weight, compute_game_score, compute_official_benchmark_score

class TestArcAgiScorer(unittest.TestCase):
    def test_level_weights_sum_to_one(self):
        for n in [6, 7, 8, 9, 10]:
            weights = [compute_level_weight(l, n) for l in range(1, n + 1)]
            self.assertAlmostEqual(sum(weights), 1.0, places=7, msg=f"Weights for N={n} must sum to 1.0")

    def test_ft09_three_of_six_ceiling(self):
        # 3 out of 6 levels cleared: W_3 = 3*4 / (6*7) = 12/42 = 2/7 ~ 28.5714%
        levels = [
            {"level": 1, "completed": True, "human_actions": 10, "agent_actions": 10},
            {"level": 2, "completed": True, "human_actions": 10, "agent_actions": 10},
            {"level": 3, "completed": True, "human_actions": 10, "agent_actions": 10},
            {"level": 4, "completed": False},
            {"level": 5, "completed": False},
            {"level": 6, "completed": False},
        ]
        res = compute_game_score(levels, 6)
        expected_pct = (12.0 / 42.0) * 100.0
        self.assertAlmostEqual(res["incomplete_ceiling"], expected_pct, places=4)
        self.assertAlmostEqual(res["game_score"], expected_pct, places=4)

    def test_perfect_game(self):
        levels = [
            {"level": l, "completed": True, "human_actions": 15, "agent_actions": 15}
            for l in range(1, 11)
        ]
        res = compute_game_score(levels, 10)
        self.assertAlmostEqual(res["game_score"], 100.0, places=5)
        self.assertTrue(res["solved"])

    def test_superhuman_capped_at_one(self):
        levels = [
            {"level": l, "completed": True, "human_actions": 20, "agent_actions": 5}
            for l in range(1, 7)
        ]
        res = compute_game_score(levels, 6)
        self.assertAlmostEqual(res["game_score"], 100.0, places=5)

    def test_zero_levels_cleared(self):
        levels = [{"level": l, "completed": False} for l in range(1, 7)]
        res = compute_game_score(levels, 6)
        self.assertEqual(res["game_score"], 0.0)
        self.assertEqual(res["levels_completed"], 0)

    def test_benchmark_aggregation(self):
        g1 = {
            "total_levels": 6,
            "levels": [{"level": l, "completed": True, "human_actions": 10, "agent_actions": 10} for l in range(1, 7)]
        }
        g2 = {
            "total_levels": 6,
            "levels": [{"level": l, "completed": False} for l in range(1, 7)]
        }
        bench = compute_official_benchmark_score([g1, g2])
        self.assertAlmostEqual(bench["official_aggregate_score"], 50.0, places=5)
        self.assertEqual(bench["games_fully_solved"], 1)
        self.assertAlmostEqual(bench["games_solve_rate_pct"], 50.0, places=5)

if __name__ == "__main__":
    unittest.main()
