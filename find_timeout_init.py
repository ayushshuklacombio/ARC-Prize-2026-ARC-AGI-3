with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

for line_no, line in enumerate(text.splitlines(), 1):
    if "_timeout =" in line or "timeout=" in line:
        if 4200 <= line_no <= 4350:
            print(f"{line_no}: {line}")
