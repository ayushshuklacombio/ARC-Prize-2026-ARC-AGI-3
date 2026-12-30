with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(7255, min(7290, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
