with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("--- LINES 2590-2610 ---")
for i in range(2589, min(2610, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")

print("\n--- LINES 2730-2770 ---")
for i in range(2729, min(2770, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
