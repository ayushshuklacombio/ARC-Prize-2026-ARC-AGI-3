import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c17 = "".join(nb["cells"][17]["source"])
print(c17)
