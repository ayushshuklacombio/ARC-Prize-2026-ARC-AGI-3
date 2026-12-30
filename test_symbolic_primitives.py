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

def find_path_to_nearest(start, goals, obstacles=None, shape=(64, 64)):
    if obstacles is None:
        obstacles = set()
    elif isinstance(obstacles, (list, tuple)):
        obstacles = set(obstacles)
    if isinstance(goals, set):
        goal_set = goals
    elif isinstance(goals, (list, tuple)):
        goal_set = set(goals)
    else:
        goal_set = {goals}
    if start in goal_set:
        return []
    queue = deque([(start[0], start[1], [])])
    visited = {start}
    directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT')]
    while queue:
        r, c, path = queue.popleft()
        if (r, c) in goal_set:
            return path
        for dr, dc, act in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < shape[0] and 0 <= nc < shape[1] and (nr, nc) not in obstacles and (nr, nc) not in visited:
                visited.add((nr, nc))
                queue.append((nr, nc, path + [act]))
    return []

def manhattan_distance(p1, p2):
    return abs(p1[0] - p2[0]) + abs(p1[1] - p2[1])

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

class TestSymbolicPrimitives(unittest.TestCase):
    def setUp(self):
        self.sample_ascii = (
            "######\n"
            "#A..G#\n"
            "#.##.#\n"
            "#..K.#\n"
            "######\n"
        )
        self.shape = (5, 6)

    def test_find_char_coords(self):
        a_coords = find_char_coords(self.sample_ascii, 'A')
        g_coords = find_char_coords(self.sample_ascii, 'G')
        k_coords = find_char_coords(self.sample_ascii, 'K')
        self.assertEqual(a_coords, [(1, 1)])
        self.assertEqual(g_coords, [(1, 4)])
        self.assertEqual(k_coords, [(3, 3)])
        self.assertEqual(find_char_coords(self.sample_ascii, 'Z'), [])

    def test_grid_to_obstacles(self):
        obs = grid_to_obstacles(self.sample_ascii, passable=('.', ' ', 'A', 'G', 'K'))
        self.assertIn((0, 0), obs)
        self.assertIn((2, 2), obs)
        self.assertIn((2, 3), obs)
        self.assertNotIn((1, 1), obs) # 'A' is passable
        self.assertNotIn((1, 4), obs) # 'G' is passable

    def test_bfs_path_simple(self):
        obs = grid_to_obstacles(self.sample_ascii, passable=('.', ' ', 'A', 'G', 'K'))
        path = bfs_path((1, 1), (1, 4), obstacles=obs, shape=self.shape)
        self.assertEqual(path, ['RIGHT', 'RIGHT', 'RIGHT'])

    def test_bfs_path_around_obstacle(self):
        obs = grid_to_obstacles(self.sample_ascii, passable=('.', ' ', 'A', 'G', 'K'))
        path = bfs_path((1, 1), (3, 3), obstacles=obs, shape=self.shape)
        # Cannot go through (2, 2) or (2, 3)
        self.assertTrue(len(path) > 0)
        # Verify valid path
        r, c = 1, 1
        for act in path:
            if act == 'UP': r -= 1
            elif act == 'DOWN': r += 1
            elif act == 'LEFT': c -= 1
            elif act == 'RIGHT': c += 1
            self.assertNotIn((r, c), obs)
        self.assertEqual((r, c), (3, 3))

    def test_find_path_to_nearest(self):
        obs = grid_to_obstacles(self.sample_ascii, passable=('.', ' ', 'A', 'G', 'K'))
        # Goals: G at (1, 4), K at (3, 3). From (1, 2), G is 2 steps away, K is 4 steps away.
        path = find_path_to_nearest((1, 2), goals=[(1, 4), (3, 3)], obstacles=obs, shape=self.shape)
        self.assertEqual(path, ['RIGHT', 'RIGHT'])

    def test_unreachable_returns_empty(self):
        obs = {(0, 1), (1, 0), (1, 2), (2, 1)}
        path = bfs_path((1, 1), (4, 4), obstacles=obs, shape=self.shape)
        self.assertEqual(path, [])

if __name__ == '__main__':
    unittest.main()

