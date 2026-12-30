with open('best_candidate.patch', 'r', encoding='utf-8') as f:
    patch_lines = f.readlines()

print(f"Total lines in best_candidate.patch: {len(patch_lines)}")
headers = [line.strip() for line in patch_lines if line.startswith('---') or line.startswith('+++') or line.startswith('diff')]
for h in headers[:20]:
    print(h)
