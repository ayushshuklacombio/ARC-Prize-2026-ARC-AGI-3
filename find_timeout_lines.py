with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

for line_no, line in enumerate(text.splitlines(), 1):
    if any(k in line for k in ["read_timeout", "_yield_on_timeout", "request_timeout_seconds", "43.75"]):
        print(f"{line_no}: {line[:120]}")
