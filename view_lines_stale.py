with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("--- LINES 8560-8600 ---")
for i in range(8560, min(8600, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
