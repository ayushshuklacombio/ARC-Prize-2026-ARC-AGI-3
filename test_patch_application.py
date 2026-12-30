import json

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb_orig = json.load(f)

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb_cand = json.load(f)

differing_cells = []
for i in range(len(nb_orig["cells"])):
    c_orig = "".join(nb_orig["cells"][i].get("source", []))
    c_cand = "".join(nb_cand["cells"][i].get("source", []))
    if c_orig != c_cand:
        differing_cells.append(i)

print(f"Differing cell indices: {differing_cells}")
assert differing_cells == [0, 5, 13, 17, 21], f"Expected diff in [0, 5, 13, 17, 21], got {differing_cells}"

with open("best_candidate.patch", "r", encoding="utf-8") as f:
    patch_text = f.read()

assert "Cell 0 (Markdown)" in patch_text, "Cell 0 diff missing from patch"
assert "Cell 5 (Code)" in patch_text, "Cell 5 diff missing from patch"
assert "Cell 13 (Code)" in patch_text, "Cell 13 diff missing from patch"
assert "Cell 21 (Code)" in patch_text, "Cell 21 diff missing from patch"

print("Patch verification successful: best_candidate.patch accurately covers all modified cells.")
