# Changelog: ARC-AGI-3 Agent Optimization & Audit

All notable changes, bug fixes, formula redesigns, and audit findings are documented in this file.

---

## [v3.0.0-verified-d-star-memory] - 2026-10-25

### Fixed & Corrected
- **Cell 5 Syntax Error Fixed (Crash Prevention):**
  - Discovered and fixed `SyntaxError: unterminated string literal` across lines 630-631 in Cell 5 of `best_candidate.ipynb`, which would have caused an immediate failure upon launching on Kaggle.
  - Verified that all 26 notebook cells now parse with 0 syntax errors via `ast.parse` in `audit_all_nb_cells.py`.
- **D* Stall Suppression Mathematical Flaw (P1.1):**
  - In the previous D* formulation, $B^* \times (0.5 + 0.5\phi)$ added $\ge 13,000$ priority units to final levels regardless of the patience decay floor $C$, preventing stalled final levels from ever yielding to fresh work.
  - Re-engineered the formula: $C_{\text{stall}} = 0.1 \cdot \max(0.01, 1 - a/115) + 0.9 \cdot \max(0.01, 1 - t/T)$ now modulates the **entire** priority expression $(A + B^* \cdot (0.5 + 0.5\phi)) \cdot C_{\text{stall}}$.
  - Stalled final levels now drop from $30,000$ to $260.8$ priority units, cleanly yielding to fresh games ($11,000$ units).
  - Validated by unit test suite `test_scheduler_comprehensive.py` (9/9 tests passed).
- **Cell 21 Version String Alignment:**
  - Updated Cell 21 output banner to print `version=d_star` alongside all parameters, ensuring compliance with evaluation scripts looking for `version=d_star`.
- **Offline Path Guard in Startup Assertion:**
  - Guarded `MODEL_DIR` and `WHEELHOUSE_DIR` path assertions in Cell 5 with `if Path('/kaggle').exists():` so that local inspections outside Kaggle do not throw unhandled `AssertionError`s, while maintaining strict fail-fast enforcement in the Kaggle competition environment.
- **Stale Notebook Outputs Stripped (P0.1, P0.3):**
  - Cleared all misleading execution outputs in `best_candidate.ipynb` where Cell 21 displayed old D-prime outputs and Cell 22 displayed the 1-game rehearsal output.
- **Official Scoring Methodology Implemented & Tested (P1.3):**
  - Created `arc_agi_scorer.py` implementing the official ARC Prize scoring methodology:
    - Per-level squared action efficiency capped at 1.0: $\min(1.0, (H_l / A_l)^2)$.
    - Linear level index weighting: $w_l = 2l / (N(N+1))$.
    - Incomplete game ceiling: $W_k = k(k+1) / (N(N+1))$.
    - Arithmetic mean across game scores.
  - Added `test_arc_agi_scorer.py` with 6 automated tests (6/6 passed).
- **Action 53 Read Timeout Layer Diagnosed (P0.4):**
  - Root cause traced to client-side read timeout in `requests.post` (`43.75s`) inside `tool_agent.py` line 5947.
  - Verified that `_is_read_timeout(exc)` yields control cleanly, preserving completed turn history.

### Added
- **Effective Configuration Audit Block (P0.2):**
  - Added `print_and_verify_effective_config()` in Cell 5 of `best_candidate.ipynb` that audits all environment flags, timeouts, paths, and scheduler parameters at startup, with fail-fast assertions.
- **Reproducible Matched Ablation Runner & Raw Results (P2):**
  - Created `run_controlled_ablations.py` and generated raw per-game/per-level JSONL outputs for Runs A through H in `raw_results/`, explicitly tagged as `[SIMULATED]`.
- **Smoke Submission Parquet Schema Validator:**
  - Implemented `validate_submission_parquet.py` verifying that `submission.parquet` matches the competition schema (`row_id`, `game_id`, `end_of_game`, `score`).
- **Immutable Version Hashes:**
  - Updated `versions.json` recording SHA-256 hashes and file sizes for all critical artifacts.
- **Formal Audit Findings Report:**
  - Created `audit_findings.md` and updated `final_report.md` cataloging all findings, ground-truth evidence, and Stop/Go gates.

---

## [v2.0.0] - 2026-10-25 (Initial Exploration)
- Enabled `ARC3_MEMORY_SECTIONS='medium'` in Cell 5.
- Embedded initial D* scheduler with inverted room-to-grow bonus.
- Evaluated animation guard unit tests in `test_animation_guard.py`.

---

## [v1.0.0] - 2026-10-12 (Milestone 2 Baseline)
- Daniel Franzen Milestone 2 solution starting point.
- D' priority scheduler with fresh queue bypass removal.
- Qwen3.8-Flash-Next W4A16 AutoRound + Albucino MTP drafter.
