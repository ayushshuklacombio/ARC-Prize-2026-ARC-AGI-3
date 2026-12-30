import json
import numpy as np
from typing import Dict, List, Any

def compute_level_weight(level_idx: int, total_levels: int) -> float:
    """Linear weighting by level index: w_l = 2*l / (N*(N+1)). Sum over 1..N is 1.0."""
    return (2.0 * level_idx) / (total_levels * (total_levels + 1.0))

def compute_game_score(levels_data: List[Dict[str, Any]], total_levels: int) -> Dict[str, Any]:
    """
    Computes game score according to official ARC-AGI-3 methodology:
    - Squared human action efficiency capped at 1.0 per level: min(1.0, (H_l / A_l)^2)
    - Linear level index weighting: w_l
    - Incomplete game ceiling: sum_{j=1..k} w_j
    """
    total_levels = max(1, int(total_levels))
    weighted_score_sum = 0.0
    levels_completed = 0
    per_level_results = []
    
    for lvl_idx in range(1, total_levels + 1):
        w_l = compute_level_weight(lvl_idx, total_levels)
        # Find level data if attempted
        lvl_data = next((d for d in levels_data if d.get("level") == lvl_idx), None)
        
        if lvl_data and lvl_data.get("completed", False):
            levels_completed += 1
            h_actions = max(1.0, float(lvl_data.get("human_actions", 10.0)))
            a_actions = max(1.0, float(lvl_data.get("agent_actions", 10.0)))
            # Squared efficiency capped at 1.0
            eff = min(1.0, (h_actions / a_actions) ** 2.0)
            score_contrib = w_l * eff
            weighted_score_sum += score_contrib
            per_level_results.append({
                "level": lvl_idx,
                "completed": True,
                "human_actions": h_actions,
                "agent_actions": a_actions,
                "efficiency": eff,
                "weight": w_l,
                "score_contrib": score_contrib
            })
        else:
            per_level_results.append({
                "level": lvl_idx,
                "completed": False,
                "human_actions": lvl_data.get("human_actions") if lvl_data else None,
                "agent_actions": lvl_data.get("agent_actions") if lvl_data else None,
                "efficiency": 0.0,
                "weight": w_l,
                "score_contrib": 0.0
            })
            
    # Incomplete game ceiling: sum of weights for completed levels
    w_k = (levels_completed * (levels_completed + 1.0)) / (total_levels * (total_levels + 1.0))
    final_game_score = min(w_k, weighted_score_sum) * 100.0 # Scale to 0-100
    
    return {
        "total_levels": total_levels,
        "levels_completed": levels_completed,
        "solved": (levels_completed == total_levels),
        "incomplete_ceiling": w_k * 100.0,
        "game_score": final_game_score,
        "levels": per_level_results
    }

def compute_official_benchmark_score(games_results: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Computes aggregate official benchmark metrics across all games:
    - Official Score = Mean Game Score (0-100)
    - Separate diagnostics: median game score, fully solved games, weighted completion rate, action efficiency
    """
    if not games_results:
        return {"error": "No game results provided"}
        
    game_scores = []
    total_levels_available = 0
    total_levels_cleared = 0
    total_weighted_completion = 0.0
    fully_solved_count = 0
    completed_level_efficiencies = []
    
    for g in games_results:
        g_eval = compute_game_score(g.get("levels", []), g.get("total_levels", 10))
        game_scores.append(g_eval["game_score"])
        total_levels_available += g_eval["total_levels"]
        total_levels_cleared += g_eval["levels_completed"]
        total_weighted_completion += (g_eval["incomplete_ceiling"] / 100.0)
        if g_eval["solved"]:
            fully_solved_count += 1
        for lvl in g_eval["levels"]:
            if lvl["completed"]:
                completed_level_efficiencies.append(lvl["efficiency"])
                
    official_score = float(np.mean(game_scores))
    median_score = float(np.median(game_scores))
    p25 = float(np.percentile(game_scores, 25))
    p75 = float(np.percentile(game_scores, 75))
    mean_eff = float(np.mean(completed_level_efficiencies)) if completed_level_efficiencies else 0.0
    
    return {
        "official_aggregate_score": official_score,
        "diagnostic_mean_game_score": official_score,
        "diagnostic_median_game_score": median_score,
        "diagnostic_iqr": [p25, p75],
        "total_games": len(games_results),
        "games_fully_solved": fully_solved_count,
        "games_solve_rate_pct": (fully_solved_count / len(games_results)) * 100.0,
        "total_levels_cleared": total_levels_cleared,
        "total_levels_available": total_levels_available,
        "level_completion_rate_pct": (total_levels_cleared / total_levels_available) * 100.0,
        "weighted_level_completion_pct": (total_weighted_completion / len(games_results)) * 100.0,
        "mean_action_efficiency_on_cleared": mean_eff
    }

if __name__ == "__main__":
    # Test on a sample game
    sample_game = {
        "game_id": "demo_ft09",
        "total_levels": 6,
        "levels": [
            {"level": 1, "completed": True, "human_actions": 5, "agent_actions": 5},
            {"level": 2, "completed": True, "human_actions": 8, "agent_actions": 10},
            {"level": 3, "completed": True, "human_actions": 12, "agent_actions": 20},
            {"level": 4, "completed": False, "human_actions": 15, "agent_actions": 25},
            {"level": 5, "completed": False, "human_actions": 20, "agent_actions": 0},
            {"level": 6, "completed": False, "human_actions": 25, "agent_actions": 0},
        ]
    }
    res = compute_game_score(sample_game["levels"], sample_game["total_levels"])
    print("Sample game evaluation:")
    print(f"  Levels cleared: {res['levels_completed']} / {res['total_levels']}")
    print(f"  Incomplete ceiling: {res['incomplete_ceiling']:.2f}%")
    print(f"  Final game score: {res['game_score']:.2f}%")
