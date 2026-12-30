import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c21 = "".join(nb["cells"][21]["source"])
print(c21)
