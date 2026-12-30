import json
import difflib

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb_orig = json.load(f)

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb_cand = json.load(f)

patch_lines = [
    "# Best Candidate Patch: D* (D-Star) Priority Scheduling & Animation-Aware Guard\n",
    "# Target: arc-agi-3-milestone-2-solution.ipynb\n",
    "# Summary of Changes:\n",
    "#   - Cell 0 (Markdown): Updated documentation for D* formula, animation guard, and benchmarks\n",
    "#   - Cell 21 (Code): Replaced D' priority module with D* (endgame multiplier, stall penalty floor, pace tracking)\n",
    "\n"
]

differing_cells = [0, 5, 13, 17, 21]
for idx in differing_cells:
    orig_src = nb_orig["cells"][idx]["source"]
    cand_src = nb_cand["cells"][idx]["source"]
    ctype = nb_orig["cells"][idx]["cell_type"].capitalize()
    diff = list(difflib.unified_diff(orig_src, cand_src, fromfile=f"Cell {idx} ({ctype}) [Original]", tofile=f"Cell {idx} ({ctype}) [Candidate]", n=3))
    patch_lines.append("".join(diff))
    patch_lines.append("\n" + "="*80 + "\n\n")

with open("best_candidate.patch", "w", encoding="utf-8") as f:
    f.writelines(patch_lines)

print(f"Readable best_candidate.patch written successfully ({len(''.join(patch_lines))} chars).")
