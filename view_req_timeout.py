with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("--- LINES 5885-5920 ---")
for i in range(5885, min(5920, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")

print("\n--- LINES 6615-6650 ---")
for i in range(6615, min(6650, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
