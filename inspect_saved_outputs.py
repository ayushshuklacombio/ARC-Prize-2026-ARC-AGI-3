import json

for fname in ["arc-agi-3-milestone-2-solution.ipynb", "best_candidate.ipynb"]:
    print(f"=== {fname} ===")
    with open(fname, "r", encoding="utf-8") as f:
        nb = json.load(f)
    
    # Check cell 21 outputs
    c21 = nb["cells"][21]
    print(f"Cell 21 type: {c21['cell_type']}, outputs count: {len(c21.get('outputs', []))}")
    for out in c21.get("outputs", []):
        text = "".join(out.get("text", []))
        print("Cell 21 output:", text.strip()[:200])
    
    # Check cell 22 outputs
    c22 = nb["cells"][22]
    print(f"Cell 22 type: {c22['cell_type']}, outputs count: {len(c22.get('outputs', []))}")
    for out in c22.get("outputs", []):
        text = "".join(out.get("text", []))
        for line in text.splitlines():
            if any(k in line for k in ["ft09", "timeout", "action", "score", "level", "Error", "READY", "Read timed out"]):
                print("  [C22 out]:", line[:120])
