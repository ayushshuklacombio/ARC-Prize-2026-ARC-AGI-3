with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

import re

# Search for noop_repeat_guard.py content
match = re.search(r"diff --git a/ARC3-Inference/inference/agent/noop_repeat_guard\.py.*?(?=diff --git|\Z)", text, re.DOTALL)
if match:
    guard_patch = match.group(0)
    print("=== noop_repeat_guard.py PATCH ===")
    print(guard_patch[:3000])
    if len(guard_patch) > 3000:
        print(f"... ({len(guard_patch) - 3000} chars remaining) ...")
        print(guard_patch[-1500:])
