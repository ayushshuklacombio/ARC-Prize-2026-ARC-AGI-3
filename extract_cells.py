import json
import os

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

out_dir = "extracted_cells"
os.makedirs(out_dir, exist_ok=True)

index_lines = []
for i, cell in enumerate(nb["cells"]):
    ctype = cell["cell_type"]
    ext = "py" if ctype == "code" else "md"
    filename = f"cell_{i:02d}_{ctype}.{ext}"
    filepath = os.path.join(out_dir, filename)
    source = "".join(cell.get("source", []))
    with open(filepath, "w", encoding="utf-8") as out_f:
        out_f.write(source)
    
    first_line = source.splitlines()[0] if source else "<empty>"
    index_lines.append(f"{i:02d} | {ctype:8s} | {filename} | {len(source)} chars | {first_line[:70]}")

with open(os.path.join(out_dir, "INDEX.txt"), "w", encoding="utf-8") as idx_f:
    idx_f.write("\n".join(index_lines))

print(f"Extracted {len(nb['cells'])} cells into {out_dir}/")
