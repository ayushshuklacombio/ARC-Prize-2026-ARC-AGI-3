import json

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

for i in range(6):
    src = "".join(nb["cells"][i]["source"])
    print(f"=== Cell {i} [{nb['cells'][i]['cell_type']}] (len: {len(src)}) ===")
    for line in src.splitlines()[:10]:
        print(" ", line)
