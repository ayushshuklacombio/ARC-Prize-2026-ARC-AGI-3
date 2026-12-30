with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
match = re.search(r"diff --git a/ARC3-Inference/inference/utils/openai_compat\.py.*?(?=diff --git|\Z)", text, re.DOTALL)
if match:
    compat_patch = match.group(0)
    for line in compat_patch.splitlines():
        if "timeout" in line.lower():
            print(line)
