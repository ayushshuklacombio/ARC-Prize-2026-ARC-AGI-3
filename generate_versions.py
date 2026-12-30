import hashlib
import json
import os
import sys

def sha256_file(filepath):
    if not os.path.isfile(filepath):
        return None
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

files_to_hash = [
    "arc-agi-3-milestone-2-solution.ipynb",
    "backup/arc-agi-3-milestone-2-solution.orig.ipynb",
    "best_candidate.ipynb",
    "best_candidate.patch",
    "experiment_results.csv",
    "baseline_audit.md",
    "failure_analysis.md",
    "README.md"
]

inventory = {
    "generated_at": "2026-10-28T17:30:00+05:30",
    "candidate_version": "v3.2.0-optimal-memory-symbolic-hardened",
    "file_hashes": {},
    "kaggle_environment": {
        "target_gpu": "NVIDIA RTX PRO 6000 Ada (48 GB VRAM)",
        "cuda_version": "12.8",
        "python_version": "3.10 / 3.12",
        "runtime_budget_seconds": 32400,
        "internet_access": "DISABLED"
    },
    "pinned_kaggle_inputs": {
        "arc_runtime_wheels": "/kaggle/input/competitions/arc-prize-2026-arc-agi-3/arc_agi_3_wheels",
        "target_model": "/kaggle/input/models/dfranzen/intel-qwen3.8-flash-next-w4a16-autoround/transformers/default/1",
        "draft_model": "/kaggle/input/models/dfranzen/albucino-qwen3-8-flash-next-drafter/transformers/default/1",
        "pennyroyal_wheelhouse": "/kaggle/input/datasets/dfranzen/pennyroyal-v253",
        "taaf_source_bundle": "/kaggle/input/datasets/dfranzen/taaf-kaggle-source-bundle-copy"
    }
}

for rel_path in files_to_hash:
    full_path = os.path.join(".", rel_path)
    h = sha256_file(full_path)
    if h:
        inventory["file_hashes"][rel_path] = {
            "sha256": h,
            "size_bytes": os.path.getsize(full_path)
        }

with open("versions.json", "w", encoding="utf-8") as f:
    json.dump(inventory, f, indent=2)

print("versions.json successfully created.")
for k, v in inventory["file_hashes"].items():
    print(f"  {k}: {v['sha256'][:16]}... ({v['size_bytes']} bytes)")
