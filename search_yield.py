with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

for line_no, line in enumerate(text.splitlines(), 1):
    if any(k in line for k in ["_PriorityGate", "YIELD_TOKENS", "YIELD_SECONDS", "_snapshot_priority", "acquire("]):
        print(f"{line_no}: {line[:120]}")
