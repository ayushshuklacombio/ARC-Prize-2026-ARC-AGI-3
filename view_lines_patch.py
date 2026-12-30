with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("--- LINES 8140-8170 ---")
for i in range(8135, min(8170, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")

print("\n--- LINES 8600-8630 ---")
for i in range(8595, min(8630, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
