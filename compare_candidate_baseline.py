import json

with open('best_candidate.ipynb', 'r', encoding='utf-8') as f:
    nb_cand = json.load(f)

with open('arc-agi-3-milestone-2-solution.ipynb', 'r', encoding='utf-8') as f:
    nb_base = json.load(f)

print(f"Candidate cells: {len(nb_cand['cells'])}")
print(f"Baseline cells: {len(nb_base['cells'])}")

diff_cells = []
for i in range(min(len(nb_cand['cells']), len(nb_base['cells']))):
    c_cand = "".join(nb_cand['cells'][i].get('source', []))
    c_base = "".join(nb_base['cells'][i].get('source', []))
    if c_cand != c_base:
        diff_cells.append(i)

print(f"Differing cell indices: {diff_cells}")
for idx in diff_cells:
    c_cand = "".join(nb_cand['cells'][idx].get('source', []))
    c_base = "".join(nb_base['cells'][idx].get('source', []))
    print(f"Cell {idx}: cand len={len(c_cand)}, base len={len(c_base)}")
    cand_first = c_cand.splitlines()[0] if c_cand.splitlines() else ""
    base_first = c_base.splitlines()[0] if c_base.splitlines() else ""
    print(f"  Cand line 1: {cand_first[:60]}")
    print(f"  Base line 1: {base_first[:60]}")
