import unittest
from collections import deque

def bfs_path(start, goal, obstacles=None, shape=(64, 64)):
    if obstacles is None:
        obstacles = set()
    elif isinstance(obstacles, (list, tuple)):
        obstacles = set(obstacles)
    if start == goal:
        return []
    queue = deque([(start[0], start[1], [])])
    visited = {start}
    directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
    while queue:
        r, c, path = queue.popleft()
        if (r, c) == goal:
            return path
        for dr, dc, act in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < shape[0] and 0 <= nc < shape[1] and (nr, nc) not in obstacles and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc, path + [act]))
    return []

def find_shortest_path_to_any(start, targets, obstacles=None, shape=(64, 64)):
    """
    Finds the shortest collision-free path to any target in targets.
    Returns (path, reached_target) or ([], None) if unreachable.
    """
    if obstacles is None:
        obstacles = set()
    elif isinstance(obstacles, (list, tuple)):
        obstacles = set(obstacles)
    if isinstance(targets, set):
        target_set = targets
    elif isinstance(targets, (list, tuple)):
        target_set = set(targets)
    else:
        target_set = {targets}
    if start in target_set:
        return [], start
    queue = deque([(start[0], start[1], [])])
    visited = {start}
    directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
    while queue:
        r, c, path = queue.popleft()
        if (r, c) in target_set:
            return path, (r, c)
        for dr, dc, act in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < shape[0] and 0 <= nc < shape[1] and (nr, nc) not in obstacles and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc, path + [act]))
    return [], None

def solve_collection_mission(avatar, targets, door=None, obstacles=None, shape=(64, 64)):
    """
    Greedily collects all targets in minimum steps, then routes to exit door if specified.
    Returns the concatenated macro-action path.
    """
    if obstacles is None:
        obstacles = set()
    elif isinstance(obstacles, (list, tuple)):
        obstacles = set(obstacles)
    current = avatar
    full_path = []
    remaining = set(targets)
    while remaining:
        path, nearest = find_shortest_path_to_any(current, remaining, obstacles, shape)
        if not path and current not in remaining:
            # Cannot reach any remaining item
            break
        full_path.extend(path)
        current = nearest if nearest is not None else current
        if nearest in remaining:
            remaining.remove(nearest)
    if door is not None and current != door:
        door_path = bfs_path(current, door, obstacles, shape)
        full_path.extend(door_path)
    return full_path

def find_char_coords(ascii_grid, target_char):
    if not isinstance(ascii_grid, str):
        return []
    lines = [l for l in ascii_grid.splitlines() if l.strip()]
    coords = []
    for r, row in enumerate(lines):
        for c, ch in enumerate(row):
            if ch == target_char:
                coords.append((r, c))
    return coords

def grid_to_obstacles(ascii_grid, passable=('.', ' ')):
    if not isinstance(ascii_grid, str):
        return set()
    passable_set = set(passable)
    lines = [l for l in ascii_grid.splitlines() if l.strip()]
    obstacles = set()
    for r, row in enumerate(lines):
        for c, ch in enumerate(row):
            if ch not in passable_set:
                obstacles.add((r, c))
    return obstacles

class TestSystem2Planner(unittest.TestCase):
    def setUp(self):
        # 7x7 grid with avatar A, 2 keys K, exit door D, obstacles #
        self.sample_grid = (
            "#######\n"
            "#A...K#\n"
            "#.###.#\n"
            "#...K.#\n"
            "#.###.#\n"
            "#....D#\n"
            "#######\n"
        )
        self.shape = (7, 7)

    def test_find_shortest_path_to_any(self):
        obs = grid_to_obstacles(self.sample_grid, passable=('.', ' ', 'A', 'K', 'D'))
        keys = find_char_coords(self.sample_grid, 'K')
        self.assertEqual(len(keys), 2)
        # From (1, 1), key at (1, 5) is 4 steps away. Key at (3, 4) is 5 steps away.
        path, target = find_shortest_path_to_any((1, 1), keys, obstacles=obs, shape=self.shape)
        self.assertEqual(target, (1, 5))
        self.assertEqual(path, ['RIGHT', 'RIGHT', 'RIGHT', 'RIGHT'])

    def test_solve_collection_mission(self):
        obs = grid_to_obstacles(self.sample_grid, passable=('.', ' ', 'A', 'K', 'D'))
        avatar = find_char_coords(self.sample_grid, 'A')[0]
        keys = find_char_coords(self.sample_grid, 'K')
        door = find_char_coords(self.sample_grid, 'D')[0]
        
        full_path = solve_collection_mission(avatar, keys, door=door, obstacles=obs, shape=self.shape)
        self.assertTrue(len(full_path) > 0)
        
        # Simulate execution of full_path
        r, c = avatar
        collected = set()
        for act in full_path:
            if act == 'UP': r -= 1
            elif act == 'DOWN': r += 1
            elif act == 'LEFT': c -= 1
            elif act == 'RIGHT': c += 1
            self.assertNotIn((r, c), obs, f"Path collided with obstacle at {(r, c)}")
            if (r, c) in keys:
                collected.add((r, c))
                
        self.assertEqual(collected, set(keys), "All keys must be collected along the path")
        self.assertEqual((r, c), door, "Final position must be at the door")

    def test_empty_or_already_at_target(self):
        obs = set()
        path, target = find_shortest_path_to_any((2, 2), [(2, 2)], obstacles=obs, shape=self.shape)
        self.assertEqual(path, [])
        self.assertEqual(target, (2, 2))

if __name__ == '__main__':
    unittest.main()
