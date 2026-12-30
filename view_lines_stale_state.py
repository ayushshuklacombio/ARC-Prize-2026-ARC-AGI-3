with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    lines = f.readlines()

for i in range(960, 1040):
    print(f"{i+1}: {lines[i]}", end="")
