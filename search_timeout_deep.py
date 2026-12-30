with open("extracted_cells/cell_03_code.py", "r", encoding="utf-8") as f:
    text = f.read()

import re
matches = re.findall(r".{0,40}timeout.{0,40}", text)
for m in matches:
    if any(k in m for k in ["read", "client", "post", "request", "remaining", "budget"]):
        print(m.strip())
