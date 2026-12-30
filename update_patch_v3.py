import json
import difflib

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    nb_orig = json.load(f)

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb_cand = json.load(f)

patch_lines = [
    "# ==============================================================================\n",
    "# Best Candidate Patch (v3.0.0-verified)\n",
    "# Target Base: arc-agi-3-milestone-2-solution.ipynb\n",
    "# Enhancements Applied:\n",
    "#   1. Cell 0 (Markdown): Updated technical specs, memory mode, D* stall fix.\n",
    "#   2. Cell 5 (Code): Enabled ARC3_MEMORY_SECTIONS='medium' + Added Effective Configuration Audit Block.\n",
    "#   3. Cell 21 (Code): D* Fixed Priority Scheduler with Stall Suppression modulating whole priority.\n",
    "#   4. Cleared stale outputs in candidate notebook to eliminate mismatched execution logs.\n",
    "# ==============================================================================\n\n"
]

# Diff of Cell 0
orig_c0 = nb_orig["cells"][0]["source"]
cand_c0 = nb_cand["cells"][0]["source"]
diff_c0 = list(difflib.unified_diff(orig_c0, cand_c0, fromfile="Cell 0 (Markdown) [Original]", tofile="Cell 0 (Markdown) [v3 Candidate]", n=3))
patch_lines.append("".join(diff_c0))
patch_lines.append("\n" + "="*80 + "\n\n")

# Diff of Cell 5
orig_c5 = nb_orig["cells"][5]["source"]
cand_c5 = nb_cand["cells"][5]["source"]
diff_c5 = list(difflib.unified_diff(orig_c5, cand_c5, fromfile="Cell 5 (Code) [Original Setup]", tofile="Cell 5 (Code) [Setup with Medium Memory & Config Audit]", n=3))
patch_lines.append("".join(diff_c5))
patch_lines.append("\n" + "="*80 + "\n\n")

# Diff of Cell 21
orig_c21 = nb_orig["cells"][21]["source"]
cand_c21 = nb_cand["cells"][21]["source"]
diff_c21 = list(difflib.unified_diff(orig_c21, cand_c21, fromfile="Cell 21 (Code) [D' Priority]", tofile="Cell 21 (Code) [Fixed D* Priority]", n=3))
patch_lines.append("".join(diff_c21))

with open("best_candidate.patch", "w", encoding="utf-8") as f:
    f.writelines(patch_lines)

print(f"best_candidate.patch successfully updated ({len(''.join(patch_lines))} chars).")
