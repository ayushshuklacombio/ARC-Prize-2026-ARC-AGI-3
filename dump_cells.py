import json

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

for idx in [0, 1, 4, 6, 8, 10, 12, 14, 16, 17, 18, 20, 21, 22, 23, 24, 25]:
    cell = nb["cells"][idx]
    print(f"==================== CELL {idx} ({cell['cell_type']}) ====================")
    text = "".join(cell.get("source", []))
    print(text[:2500])
    if len(text) > 2500:
        print(f"\n... [TRUNCATED {len(text) - 2500} chars] ...\n")
        print(text[-1000:])
