with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("--- LINES 4230-4260 ---")
for i in range(4229, min(4260, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")

print("\n--- LINES 6960-7000 ---")
for i in range(6959, min(7000, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
