with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

lines = text.splitlines()
diff_headers = [line for line in lines if line.startswith("diff --git") or line.startswith("--- ") or line.startswith("+++ ")]
for h in diff_headers:
    print(h)
