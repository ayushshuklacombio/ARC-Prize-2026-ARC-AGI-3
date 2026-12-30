import json
import sys

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
for i, cell in enumerate(nb['cells']):
    ctype = cell['cell_type']
    source = "".join(cell.get('source', []))
    lines = source.splitlines()
    first_line = lines[0] if lines else "<empty>"
    print(f"Cell {i:02d} [{ctype}]: {first_line[:90]} (lines: {len(lines)}, chars: {len(source)})")
