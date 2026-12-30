from collections import defaultdict
from typing import Sequence, Any

Grid = Sequence[Sequence[int]]

def _collapse_frames(before: Grid | None, frames: Sequence[Grid]) -> list[Grid]:
    collapsed = []
    if before is not None:
        collapsed.append(before)
    for grid in frames:
        if collapsed and collapsed[-1] == grid:
            continue
        collapsed.append(grid)
    return collapsed

def _transient_cells(chain: Sequence[Grid]) -> list[tuple[int, int]]:
    changes: defaultdict[tuple[int, int], int] = defaultdict(int)
    for before, after in zip(chain, chain[1:]):
        rows = max(len(before), len(after))
        for row in range(rows):
            before_row = before[row] if row < len(before) else ()
            after_row = after[row] if row < len(after) else ()
            for col in range(max(len(before_row), len(after_row))):
                old = before_row[col] if col < len(before_row) else None
                new = after_row[col] if col < len(after_row) else None
                if old != new:
                    changes[(row, col)] += 1
    return sorted(cell for cell, count in changes.items() if count >= 2)

def summarize_animation(chain: Sequence[Grid]) -> dict[str, Any] | None:
    if len(chain) <= 2:
        return None
    transient = _transient_cells(chain)
    summary: dict[str, Any] = {
        "frames": len(chain) - 1,
        "transient_pixels": len(transient),
    }
    if transient:
        rows = [cell[0] for cell in transient]
        cols = [cell[1] for cell in transient]
        summary["transient_bbox"] = [min(rows), min(cols), max(rows), max(cols)]
    return summary

def evaluate_action_noop(before: Grid, frames: Sequence[Grid], batch_size: int = 2, batch_noop_block: bool = True):
    final_frame = frames[-1] if frames else before
    gameplay_changed = (before != final_frame)
    chain = _collapse_frames(before, frames)
    animation_summary = summarize_animation(chain)
    payload = {
        "gameplay_changed": gameplay_changed,
        "animation": animation_summary
    }
    
    # Original Franzen check:
    orig_is_noop = (
        batch_noop_block and batch_size >= 2 and not payload.get("gameplay_changed", True)
    )
    
    # Patched animation-aware check:
    transient_px = (payload.get("animation") or {}).get("transient_pixels", 0)
    patched_is_noop = (
        batch_noop_block and batch_size >= 2 and not payload.get("gameplay_changed", True) and not transient_px
    )
    
    return {
        "gameplay_changed": gameplay_changed,
        "transient_pixels": transient_px,
        "orig_is_noop": orig_is_noop,
        "patched_is_noop": patched_is_noop
    }

# Run tests
board_static = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
board_transient = [[0, 0, 0], [0, 2, 0], [0, 0, 0]]
board_changed = [[0, 0, 0], [0, 3, 0], [0, 0, 0]]

# Test 1: True unchanged board (no animation)
res1 = evaluate_action_noop(board_static, [board_static])
print("Test 1 (True unchanged board):", res1)
assert res1["orig_is_noop"] == True and res1["patched_is_noop"] == True, "Test 1 failed"

# Test 2: Transient animation (flash to 2 and back to 1)
res2 = evaluate_action_noop(board_static, [board_transient, board_static])
print("Test 2 (Transient animation, reverted final):", res2)
assert res2["orig_is_noop"] == True, "Original should falsely claim no-op"
assert res2["patched_is_noop"] == False, "Patched must recognize transient animation as NOT no-op"

# Test 3: Permanently changed board
res3 = evaluate_action_noop(board_static, [board_changed])
print("Test 3 (Permanent change):", res3)
assert res3["orig_is_noop"] == False and res3["patched_is_noop"] == False, "Test 3 failed"

# Test 4: Permanently changed board with transient intermediate frames
res4 = evaluate_action_noop(board_static, [board_transient, board_changed])
print("Test 4 (Permanent change with transient frame):", res4)
assert res4["orig_is_noop"] == False and res4["patched_is_noop"] == False, "Test 4 failed"

print("\nALL ANIMATION NO-OP UNIT TESTS PASSED!")
