import math

def norm(n):
    n_clamped = min(10, max(6, n))
    return 55.0 / (n_clamped * (n_clamped + 1) / 2.0)

def d_prime_val(level, actions, tokens, pace, total_levels, phi=1.0):
    level = max(1, int(level))
    n = total_levels or 10
    n_clamped = min(10, max(6, n))
    nr = 55.0 / (n_clamped * (n_clamped + 1) / 2.0)
    a = max(0.0, float(actions))
    t = max(0.0, float(tokens))
    
    A = (1.0 + 0.5 * (level - 1)) * nr
    A *= (300.0 / (300.0 + a)) ** 2.5
    if pace > 0:
        A *= min(4.0, max(0.25, (30000.0 / max(1.0, pace)) ** 0.4))
        
    scale = 225000.0
    rel = pace if pace > 0 else 30000.0
    scale *= min(2.0, max(0.5, rel / 30000.0)) ** 0.5
    
    floor = 0.1
    C = (0.1 * max(floor, 1.0 - a / 115.0) + 0.9 * max(floor, 1.0 - t / scale))
    
    remaining = max(0, n - level)
    b0 = 8.0 if (level >= 4 and remaining == 0) else 0.0
    B_raw = (b0, 10.0, 14.0, 16.0)[min(remaining, 3)]
    
    return A * C + B_raw * phi

# Test various scenarios
scenarios = [
    ("Fresh Game (Level 1, 0 act, 0 tok, N=10)", 1, 0, 0, 0, 10, 1.0),
    ("Fresh Game (Level 1, 0 act, 0 tok, N=6)", 1, 0, 0, 0, 6, 1.0),
    ("Active Level 1 (10 act, 5k tok, N=10)", 1, 10, 5000, 0, 10, 1.0),
    ("Struggling Level 1 (60 act, 80k tok, N=10)", 1, 60, 80000, 0, 10, 1.0),
    ("Exhausted Level 1 (120 act, 250k tok, N=10)", 1, 120, 250000, 0, 10, 1.0),
    ("Level 2 Clean (5 act, 3k tok, pace=20k, N=10)", 2, 5, 3000, 20000, 10, 1.0),
    ("Level 3 Mid (20 act, 20k tok, pace=25k, N=10)", 3, 20, 20000, 25000, 10, 1.0),
    ("Level 5 Deep (15 act, 15k tok, pace=20k, N=10)", 5, 15, 15000, 20000, 10, 1.0),
    ("Level 9 Near End (10 act, 10k tok, pace=20k, N=10)", 9, 10, 10000, 20000, 10, 1.0),
    ("Level 10 Final (10 act, 10k tok, pace=20k, N=10)", 10, 10, 10000, 20000, 10, 1.0),
    ("Level 10 Final - Tail Fade (phi=0.0)", 10, 10, 10000, 20000, 10, 0.0),
    ("Level 2 - Tail Fade (phi=0.0)", 2, 10, 10000, 20000, 10, 0.0),
]

print(f"{'Scenario':<50} | {'D_prime Priority':<18}")
print("-" * 72)
for name, lvl, act, tok, pace, n, phi in scenarios:
    val = d_prime_val(lvl, act, tok, pace, n, phi)
    print(f"{name:<50} | {val * 1000.0:>14.1f}")
