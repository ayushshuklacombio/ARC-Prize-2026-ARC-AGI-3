with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
for m in re.finditer(r"(?:timeout|read_timeout|request_timeout).*?[:=].*", text, re.IGNORECASE):
    print(m.group(0)[:120])
