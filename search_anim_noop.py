with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

import re

for line_no, line in enumerate(text.splitlines(), 1):
    if any(k in line.lower() for k in ["transient", "arc3_animation", "noop", "has_transient"]):
        print(f"{line_no}: {line[:120]}")
