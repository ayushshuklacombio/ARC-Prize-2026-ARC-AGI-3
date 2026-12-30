import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c5 = "".join(nb["cells"][5]["source"])
lines = c5.splitlines()
print(f"Total lines in Cell 5: {len(lines)}")
for idx in range(max(0, len(lines) - 25), len(lines)):
    print(f"{idx+1}: {lines[idx]}")
