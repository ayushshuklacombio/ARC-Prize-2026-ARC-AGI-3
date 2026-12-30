import json
import ast

with open("best_candidate.ipynb", "r", encoding="utf-8") as f:
    nb = json.load(f)

print(f"Total cells: {len(nb['cells'])}")
for idx, cell in enumerate(nb["cells"]):
    ctype = cell["cell_type"]
    source = "".join(cell.get("source", []))
    lines = source.splitlines()
    outputs = cell.get("outputs", [])
    exec_count = cell.get("execution_count", None)
    
    first_line = lines[0] if lines else "<empty>"
    status = "OK"
    if ctype == "code":
        # Check syntax (ignoring ipython magics like %%writefile, !, %)
        code_lines = [l for l in lines if not l.strip().startswith("!") and not l.strip().startswith("%")]
        pure_code = "\n".join(code_lines)
        try:
            ast.parse(pure_code)
        except Exception as e:
            status = f"SyntaxError: {e}"
            
    print(f"Cell {idx:02d} [{ctype:8s}]: {len(lines):4d} lines, {len(outputs):2d} outs, exec={exec_count} | {first_line[:50]} | {status}")
