import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print("=== CELL 5 CHECK ===")
c5 = "".join(nb["cells"][5]["source"])
print("Contains print_and_verify_effective_config:", "def print_and_verify_effective_config()" in c5)
print("Contains ARC3_MEMORY_SECTIONS:", "ARC3_MEMORY_SECTIONS" in c5)
print("Contains ARC3_ANIMATION:", "ARC3_ANIMATION" in c5)
print("Contains ARC3_BATCH_NOOP_BLOCK:", "ARC3_BATCH_NOOP_BLOCK" in c5)
print("Contains ARC3_STALE_STATE_BLOCK:", "ARC3_STALE_STATE_BLOCK" in c5)

print("\n=== CELL 21 CHECK ===")
c21 = "".join(nb["cells"][21]["source"])
print("Contains version=d_star:", "version='d_star'" in c21 or 'version="d_star"' in c21)
print("Contains (A + B * (0.5 + 0.5 * phi)) * C_stall:", "(A + B * (0.5 + 0.5 * phi)) * C_stall" in c21 or "(A + B * (0.5 + 0.5*phi)) * C_stall" in c21)
print("Contains c_stall formula:", "0.1 * max(0.01, 1 - a / 115) + 0.9 * max(0.01, 1 - t / T)" in c21)

# Print lines around the formula in Cell 21
for line in c21.splitlines():
    if "priority =" in line.lower() or "c_stall" in line.lower() or "version" in line.lower():
        print("  Cell 21 line:", line.strip())
