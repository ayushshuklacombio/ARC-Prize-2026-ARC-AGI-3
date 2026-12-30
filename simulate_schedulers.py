import random
import numpy as np

# Let's model a realistic distribution of ARC-AGI-3 games:
# Out of 110 games:
# Some games are easy (solvable in 2-4 levels with low tokens/actions)
# Some games are medium (solvable up to level 5-8 with moderate tokens/actions)
# Some games are hard/deceptive (agent gets stuck on level 1 or 2, burning hundreds of thousands of tokens)
# Some games are long (10 levels, highly rewarding if completed)

class GameSim:
    def __init__(self, gid, total_levels, difficulty):
        self.gid = gid
        self.total_levels = total_levels
        self.difficulty = difficulty # 0: easy, 1: medium, 2: hard/impossible
        self.current_level = 1
        self.actions_this_level = 0
        self.tokens_this_level = 0
        self.total_tokens = 0
        self.completed_levels = 0
        self.finished = False
        self.solved = False
        self.pace_tokens = []

    def get_pace(self):
        if not self.pace_tokens:
            return 0.0
        return sum(self.pace_tokens) / len(self.pace_tokens)

    def step_work(self, token_chunk=4000):
        # Perform work in token chunks
        if self.finished:
            return
        self.tokens_this_level += token_chunk
        self.total_tokens += token_chunk
        self.actions_this_level += 2

        # Probability of solving current level per chunk
        if self.difficulty == 0:
            p_solve = 0.25 # solves in ~16k tokens
            max_tokens_before_giveup = 80000
        elif self.difficulty == 1:
            p_solve = 0.12 # solves in ~33k tokens
            max_tokens_before_giveup = 150000
        else: # hard / impossible
            p_solve = 0.015 # rarely solves
            max_tokens_before_giveup = 250000

        if random.random() < p_solve:
            self.pace_tokens.append(self.tokens_this_level)
            self.completed_levels += 1
            if self.current_level >= self.total_levels:
                self.finished = True
                self.solved = True
            else:
                self.current_level += 1
                self.actions_this_level = 0
                self.tokens_this_level = 0
        elif self.tokens_this_level >= max_tokens_before_giveup:
            # Game stalled / failed
            self.finished = True

def run_simulation(scheduler_type, seed=42, total_token_budget=15_000_000, max_active=10):
    random.seed(seed)
    np.random.seed(seed)
    
    # 110 games
    games = []
    for i in range(110):
        tot_lvl = random.choice([6, 7, 8, 9, 10])
        diff = random.choices([0, 1, 2], weights=[0.25, 0.35, 0.40])[0]
        games.append(GameSim(f"g_{i}", tot_lvl, diff))

    active_indices = []
    total_tokens_spent = 0

    while total_tokens_spent < total_token_budget:
        remaining_ratio = 1.0 - (total_tokens_spent / total_token_budget)
        tail_fraction = remaining_ratio / 0.4 # tail window 40%

        # Remove finished games from active
        active_indices = [idx for idx in active_indices if not games[idx].finished]

        # Calculate priorities for all unfinished games
        priorities = []
        for idx, g in enumerate(games):
            if g.finished:
                priorities.append(-1e9)
                continue

            lvl = g.current_level
            act = g.actions_this_level
            tok = g.tokens_this_level
            pace = g.get_pace()
            n = g.total_levels
            n_clamped = min(10, max(6, n))
            norm = 55.0 / (n_clamped * (n_clamped + 1) / 2.0)

            if scheduler_type == "franzen_orig":
                # Unstarted games jump queue
                if g.completed_levels == 0 and tok == 0:
                    pri = 2_000_000 - idx
                else:
                    # original heuristic
                    pri = (lvl / n) * 1000 - tok / 1000
            elif scheduler_type == "d_prime":
                # Current D'
                A = (1.0 + 0.5 * (lvl - 1)) * norm * ((300.0 / (300.0 + act)) ** 2.5)
                if pace > 0:
                    A *= min(4.0, max(0.25, (30000.0 / max(1.0, pace)) ** 0.4))
                scale = 225000.0 * (min(2.0, max(0.5, (pace if pace > 0 else 30000.0) / 30000.0)) ** 0.5)
                C = 0.1 * max(0.1, 1.0 - act / 115.0) + 0.9 * max(0.1, 1.0 - tok / scale)
                rem = max(0, n - lvl)
                b0 = 8.0 if (lvl >= 4 and rem == 0) else 0.0
                B = (b0, 10.0, 14.0, 16.0)[min(rem, 3)]
                phi = min(1.0, max(0.0, tail_fraction))
                pri = (A * C + B * phi) * 1000.0
            elif scheduler_type == "d_star_improved":
                # D* with endgame completion bonus and aggressive stall penalty
                A = (1.0 + 0.75 * (lvl - 1)) * norm * ((300.0 / (300.0 + act)) ** 2.5)
                if pace > 0:
                    A *= min(4.0, max(0.25, (30000.0 / max(1.0, pace)) ** 0.4))
                scale = 225000.0 * (min(2.0, max(0.5, (pace if pace > 0 else 30000.0) / 30000.0)) ** 0.5)
                # Exponential/sharper exhaustion drop when spending too many tokens on stuck level
                c_tok = max(0.01, 1.0 - tok / scale)
                c_act = max(0.01, 1.0 - act / 115.0)
                C = 0.1 * c_act + 0.9 * c_tok
                rem = max(0, n - lvl)
                # Endgame bonus: remaining==0 or 1 gets massive boost because solving the game gives full game points!
                b_endgame = 25.0 if rem == 0 else (20.0 if rem == 1 else (15.0 if rem == 2 else 10.0))
                phi = min(1.0, max(0.0, tail_fraction))
                # Fresh games don't outcompete games on level 3+
                pri = (A * C + b_endgame * (0.5 + 0.5 * phi)) * 1000.0

            priorities.append(pri)

        # Fill available slots
        available_slots = max_active - len(active_indices)
        if available_slots > 0:
            candidates = [(pri, idx) for idx, pri in enumerate(priorities) if idx not in active_indices and pri > -1e8]
            candidates.sort(reverse=True)
            for _, idx in candidates[:available_slots]:
                active_indices.append(idx)

        if not active_indices:
            break

        # Step each active game
        chunk = 4000
        for idx in list(active_indices):
            games[idx].step_work(chunk)
            total_tokens_spent += chunk

    solved_count = sum(1 for g in games if g.solved)
    total_levels_cleared = sum(g.completed_levels for g in games)
    print(f"[{scheduler_type:<18}] Solved Games: {solved_count:2d} | Cleared Levels: {total_levels_cleared:3d} | Tokens: {total_tokens_spent:,}")
    return solved_count, total_levels_cleared

print("--- Controlled Scheduler Simulation (Across 10 seeds) ---")
for sched in ["franzen_orig", "d_prime", "d_star_improved"]:
    solved_list = []
    levels_list = []
    for s in range(10):
        sol, lev = run_simulation(sched, seed=100+s)
        solved_list.append(sol)
        levels_list.append(lev)
    print(f"==> {sched:18s} MEAN SOLVED: {np.mean(solved_list):.2f} +/- {np.std(solved_list):.2f} | MEAN LEVELS: {np.mean(levels_list):.2f} +/- {np.std(levels_list):.2f}\n")
