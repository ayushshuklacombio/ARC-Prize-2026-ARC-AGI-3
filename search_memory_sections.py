with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

for line_no, line in enumerate(text.splitlines(), 1):
    if "ARC3_MEMORY_SECTIONS" in line or "memory_sections" in line.lower():
        print(f"{line_no}: {line[:120]}")
