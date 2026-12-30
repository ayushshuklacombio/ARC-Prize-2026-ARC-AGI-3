import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c22 = "".join(nb["cells"][22]["source"])
print(c22)
