with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

for line_no, line in enumerate(text.splitlines(), 1):
    if "requests.post" in line or "session.post" in line:
        print(f"{line_no}: {line}")
