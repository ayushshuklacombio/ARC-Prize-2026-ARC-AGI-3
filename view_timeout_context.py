with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

print("--- LINES 7160-7185 ---")
for i in range(7159, min(7185, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")

print("\n--- LINES 7550-7575 ---")
for i in range(7549, min(7575, len(lines))):
    print(f"{i+1}: {lines[i]}", end="")
