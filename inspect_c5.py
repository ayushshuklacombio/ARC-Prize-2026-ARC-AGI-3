import json

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

c5 = "".join(nb["cells"][5]["source"])
for line in c5.splitlines():
    if "ARC3_" in line or "def print_and_verify" in line or "assert" in line:
        print(line)
