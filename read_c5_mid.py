import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c5 = "".join(nb["cells"][5]["source"])
lines = c5.splitlines()
print("\n".join(lines[50:180]))
