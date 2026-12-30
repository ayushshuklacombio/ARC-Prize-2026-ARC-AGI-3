import unittest
from collections import deque

def space_time_bfs(start, goal, static_obstacles=None, dynamic_obstacles_by_t=None, shape=(64, 64), max_t=50):
    """
    Finds collision-free path in space-time avoiding static walls and time-varying hazards.
    Allows moves ['UP', 'DOWN', 'LEFT', 'RIGHT', 'WAIT'].
    dynamic_obstacles_by_t is a dict: t (int) -> set of (r, c) coordinates.
    """
    if static_obstacles is None:
        static_obstacles = set()
    elif isinstance(static_obstacles, (list, tuple)):
        static_obstacles = set(static_obstacles)
    if dynamic_obstacles_by_t is None:
        dynamic_obstacles_by_t = {}
        
    queue = deque([(start[0], start[1], 0, [])])
    visited = {(start[0], start[1], 0)}
    directions = [(-1, 0, 'UP'), (1, 0, 'DOWN'), (0, -1, 'LEFT'), (0, 1, 'RIGHT'), (0, 0, 'WAIT')]
    
    while queue:
        r, c, t, path = queue.popleft()
        if (r, c) == goal:
            return path
        if t >= max_t:
            continue
            
        next_t = t + 1
        hazard_tiles = dynamic_obstacles_by_t.get(next_t, set())
        
        for dr, dc, act in directions:
            nr, nc = r + dr, c + dc
            if 0 <= nr < shape[0] and 0 <= nc < shape[1]:
                if (nr, nc) not in static_obstacles and (nr, nc) not in hazard_tiles:
                    if (nr, nc, next_t) not in visited:
                        visited.add((nr, nc, next_t))
                        queue.append((nr, nc, next_t, path + [act]))
    return []

def push_box_route(avatar, box, push_dir, static_obstacles=None, shape=(64, 64)):
    """
    Computes path to push a box located at `box` in `push_dir`.
    Returns (path_to_reach_behind_box + [push_dir], new_box_pos, new_avatar_pos)
    or ([], box, avatar) if impossible.
    """
    if static_obstacles is None:
        static_obstacles = set()
    elif isinstance(static_obstacles, (list, tuple)):
        static_obstacles = set(static_obstacles)
        
    dir_deltas = {
        'UP': (-1, 0),
        'DOWN': (1, 0),
        'LEFT': (0, -1),
        'RIGHT': (0, 1)
    }
    if push_dir not in dir_deltas:
        return [], box, avatar
        
    dr, dc = dir_deltas[push_dir]
    # Pushing position is opposite of push direction
    behind_pos = (box[0] - dr, box[1] - dc)
    new_box_pos = (box[0] + dr, box[1] + dc)
    
    # Check if target box position is blocked by wall/bounds
    if not (0 <= new_box_pos[0] < shape[0] and 0 <= new_box_pos[1] < shape[1]):
        return [], box, avatar
    if new_box_pos in static_obstacles:
        return [], box, avatar
        
    # Check if behind_pos is blocked by wall/bounds
    if not (0 <= behind_pos[0] < shape[0] and 0 <= behind_pos[1] < shape[1]):
        return [], box, avatar
    if behind_pos in static_obstacles:
        return [], box, avatar
        
    # Avatar must reach behind_pos without walking through the box or walls
    obstacles_with_box = set(static_obstacles) | {box}
    
    # Use standard BFS to reach behind_pos
    queue = deque([(avatar[0], avatar[1], [])])
    visited = {avatar}
    path_to_behind = []
    found = False
    
    if avatar == behind_pos:
        found = True
        path_to_behind = []
    else:
        while queue:
            r, c, p = queue.popleft()
            if (r, c) == behind_pos:
                path_to_behind = p
                found = True
                break
            for d_name, (ddr, ddc) in dir_deltas.items():
                nr, nc = r + ddr, c + ddc
                if 0 <= nr < shape[0] and 0 <= nc < shape[1]:
                    if (nr, nc) not in obstacles_with_box and (nr, nc) not in visited:
                        visited.add((nr, nc))
                        queue.append((nr, nc, p + [d_name]))
                        
    if not found:
        return [], box, avatar
        
    # Full action sequence: walk behind box, then push
    full_path = path_to_behind + [push_dir]
    return full_path, new_box_pos, box

class TestAdvancedSpatialPrimitives(unittest.TestCase):
    def test_space_time_bfs_waits_for_hazard_to_pass(self):
        # 1D hallway: (0, 0) to (0, 2).
        # Hazard occupies (0, 1) at t=1, then moves away at t=2.
        # Agent should WAIT at t=0, then move RIGHT at t=2, RIGHT at t=3.
        start = (0, 0)
        goal = (0, 2)
        shape = (1, 3)
        dynamic_hazards = {
            1: {(0, 1)}, # hazard blocks hallway at t=1
            2: set(),     # hallway clear at t=2
            3: set()
        }
        path = space_time_bfs(start, goal, static_obstacles=set(), dynamic_obstacles_by_t=dynamic_hazards, shape=shape)
        self.assertEqual(path, ['WAIT', 'RIGHT', 'RIGHT'])

    def test_push_box_route_success(self):
        # Avatar at (1, 1), box at (1, 3). Wants to push RIGHT.
        # Pushing pos is (1, 2).
        avatar = (1, 1)
        box = (1, 3)
        path, new_box, new_avatar = push_box_route(avatar, box, 'RIGHT', shape=(5, 5))
        # Avatar walks RIGHT to (1, 2), then executes RIGHT to push box to (1, 4)
        self.assertEqual(path, ['RIGHT', 'RIGHT'])
        self.assertEqual(new_box, (1, 4))
        self.assertEqual(new_avatar, (1, 3))

    def test_push_box_blocked_by_wall(self):
        # Box is against wall at (1, 4), wall is at (1, 5). Cannot push RIGHT.
        avatar = (1, 1)
        box = (1, 4)
        walls = {(1, 5)}
        path, new_box, new_avatar = push_box_route(avatar, box, 'RIGHT', static_obstacles=walls, shape=(5, 6))
        self.assertEqual(path, [])
        self.assertEqual(new_box, box)

if __name__ == '__main__':
    unittest.main()

