import difflib
import json

with open("arc-agi-3-milestone-2-solution.ipynb", "r", encoding="utf-8") as f:
    orig_text = f.read().splitlines(keepends=True)

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    cand_text = f.read().splitlines(keepends=True)

diff = difflib.unified_diff(
    orig_text,
    cand_text,
    fromfile="a/arc-agi-3-milestone-2-solution.ipynb",
    tofile="b/best_candidate.ipynb",
    n=3
)

diff_str = "".join(diff)

with open("best_candidate.patch", "w", encoding="utf-8") as f:
    f.write(diff_str)

print(f"best_candidate.patch created successfully ({len(diff_str)} chars).")
