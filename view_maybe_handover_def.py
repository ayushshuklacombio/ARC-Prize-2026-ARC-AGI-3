with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(6935, min(6965, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
