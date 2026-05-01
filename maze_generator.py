import random
from collections import deque
from config import MAZE_WIDTH, MAZE_HEIGHT


class MazeGenerator:
    def __init__(self):
        self.width = MAZE_WIDTH
        self.height = MAZE_HEIGHT
        
    def generate(self):
        maze = [[1 for _ in range(self.width)] for _ in range(self.height)]
        
        def carve(x, y):
            maze[y][x] = 0
            directions = [(0, -2), (0, 2), (-2, 0), (2, 0)]
            random.shuffle(directions)
            
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if 0 <= nx < self.width and 0 <= ny < self.height and maze[ny][nx] == 1:
                    maze[y + dy // 2][x + dx // 2] = 0
                    carve(nx, ny)
        
        start_x, start_y = 1, 1
        carve(start_x, start_y)
        return maze
    
    def find_empty_spaces(self, maze):
        empty_spaces = []
        for y in range(self.height):
            for x in range(self.width):
                if maze[y][x] == 0:
                    empty_spaces.append((x, y))
        return empty_spaces
    
    def is_path_connected(self, maze, start, end, blocked_positions):
        queue = deque([start])
        visited = set([start])
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        while queue:
            x, y = queue.popleft()
            if (x, y) == end:
                return True
            
            for dx, dy in directions:
                nx, ny = x + dx, y + dy
                if (0 <= nx < self.width and 0 <= ny < self.height and
                    maze[ny][nx] == 0 and (nx, ny) not in visited and
                    (nx, ny) not in blocked_positions):
                    visited.add((nx, ny))
                    queue.append((nx, ny))
        
        return False
    
    def is_chokepoint(self, maze, pos, player_pos, exit_pos):
        px, py = pos
        directions = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        
        neighbors = []
        for dx, dy in directions:
            nx, ny = px + dx, py + dy
            if 0 <= nx < self.width and 0 <= ny < self.height and maze[ny][nx] == 0:
                neighbors.append((nx, ny))
        
        if len(neighbors) != 2:
            return False
        
        temp_blocked = {pos}
        return not self.is_path_connected(maze, neighbors[0], neighbors[1], temp_blocked)
    
    def generate_game_objects(self, maze):
        empty_spaces = self.find_empty_spaces(maze)
        random.shuffle(empty_spaces)
        
        used_positions = set()
        
        player_pos = empty_spaces[0]
        used_positions.add(player_pos)
        
        max_dist = 0
        exit_pos = empty_spaces[-1]
        for pos in empty_spaces[1:]:
            dist = abs(pos[0] - player_pos[0]) + abs(pos[1] - player_pos[1])
            if dist > max_dist:
                max_dist = dist
                exit_pos = pos
        used_positions.add(exit_pos)
        
        available_spaces = [pos for pos in empty_spaces if pos not in used_positions]
        random.shuffle(available_spaces)
        
        num_keys = random.randint(1, 3)
        keys = []
        for _ in range(num_keys):
            if available_spaces:
                pos = available_spaces.pop()
                keys.append(pos)
                used_positions.add(pos)
        
        doors = []
        if keys:
            for key_pos in keys:
                if available_spaces:
                    door_pos = available_spaces.pop()
                    doors.append(door_pos)
                    used_positions.add(door_pos)
        
        num_traps = random.randint(2, 5)
        traps = []
        trap_attempts = 0
        max_attempts = 50
        
        while len(traps) < num_traps and trap_attempts < max_attempts and available_spaces:
            trap_attempts += 1
            candidate_index = random.randint(0, len(available_spaces) - 1)
            candidate_pos = available_spaces[candidate_index]
            
            if self.is_chokepoint(maze, candidate_pos, player_pos, exit_pos):
                continue
            
            temp_traps = traps + [candidate_pos]
            if self.is_path_connected(maze, player_pos, exit_pos, set(temp_traps)):
                traps.append(candidate_pos)
                used_positions.add(candidate_pos)
                available_spaces.pop(candidate_index)
        
        num_monsters = random.randint(2, 4)
        monsters = []
        for _ in range(num_monsters):
            if available_spaces:
                pos = available_spaces.pop()
                monsters.append(pos)
                used_positions.add(pos)
        
        return {
            'player': player_pos,
            'exit': exit_pos,
            'keys': keys,
            'doors': doors,
            'traps': traps,
            'monsters': monsters
        }
