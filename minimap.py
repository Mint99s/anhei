import pygame
from config import (
    TILE_SIZE, MAZE_WIDTH, MAZE_HEIGHT,
    PLAYER_COLOR, MONSTER_COLOR, KEY_COLOR, DOOR_COLOR,
    TRAP_COLOR, EXIT_COLOR, WALL_COLOR, FLOOR_COLOR
)


class Minimap:
    def __init__(self, maze):
        self.maze = maze
        self.minimap_tile_size = 6
        self.explored_tiles = set()
        self.width = MAZE_WIDTH * self.minimap_tile_size
        self.height = MAZE_HEIGHT * self.minimap_tile_size
        
    def update_explored(self, visible_tiles):
        self.explored_tiles.update(visible_tiles)
        
    def draw(self, screen, player, monsters, keys, doors, traps, exit_pos, visible_tiles):
        minimap_x = 10
        minimap_y = 10
        
        pygame.draw.rect(screen, (30, 30, 30), 
                        (minimap_x - 5, minimap_y - 5, 
                         self.width + 10, self.height + 10))
        pygame.draw.rect(screen, (100, 100, 100), 
                        (minimap_x - 5, minimap_y - 5, 
                         self.width + 10, self.height + 10), 2)
        
        for tile in self.explored_tiles:
            x, y = tile
            if 0 <= y < len(self.maze) and 0 <= x < len(self.maze[0]):
                if self.maze[y][x] == 1:
                    color = WALL_COLOR
                else:
                    color = (80, 80, 80) if tile not in visible_tiles else (150, 150, 150)
                
                rect = pygame.Rect(
                    minimap_x + x * self.minimap_tile_size,
                    minimap_y + y * self.minimap_tile_size,
                    self.minimap_tile_size,
                    self.minimap_tile_size
                )
                pygame.draw.rect(screen, color, rect)
        
        if exit_pos in self.explored_tiles:
            ex, ey = exit_pos
            rect = pygame.Rect(
                minimap_x + ex * self.minimap_tile_size,
                minimap_y + ey * self.minimap_tile_size,
                self.minimap_tile_size,
                self.minimap_tile_size
            )
            pygame.draw.rect(screen, EXIT_COLOR, rect)
        
        for door in doors:
            door_pos = door.get_grid_pos()
            if door_pos in self.explored_tiles:
                dx, dy = door_pos
                rect = pygame.Rect(
                    minimap_x + dx * self.minimap_tile_size,
                    minimap_y + dy * self.minimap_tile_size,
                    self.minimap_tile_size,
                    self.minimap_tile_size
                )
                if door.locked:
                    pygame.draw.rect(screen, DOOR_COLOR, rect)
                else:
                    pygame.draw.rect(screen, (100, 100, 100), rect)
        
        for key in keys:
            if not key.collected:
                key_pos = key.get_grid_pos()
                if key_pos in self.explored_tiles:
                    kx, ky = key_pos
                    rect = pygame.Rect(
                        minimap_x + kx * self.minimap_tile_size,
                        minimap_y + ky * self.minimap_tile_size,
                        self.minimap_tile_size,
                        self.minimap_tile_size
                    )
                    pygame.draw.rect(screen, KEY_COLOR, rect)
        
        for trap in traps:
            if not trap.triggered:
                trap_pos = trap.get_grid_pos()
                if trap_pos in self.explored_tiles:
                    tx, ty = trap_pos
                    rect = pygame.Rect(
                        minimap_x + tx * self.minimap_tile_size,
                        minimap_y + ty * self.minimap_tile_size,
                        self.minimap_tile_size,
                        self.minimap_tile_size
                    )
                    pygame.draw.rect(screen, TRAP_COLOR, rect)
        
        for monster in monsters:
            monster_pos = monster.get_grid_pos()
            if monster_pos in self.explored_tiles:
                mx, my = monster_pos
                rect = pygame.Rect(
                    minimap_x + mx * self.minimap_tile_size,
                    minimap_y + my * self.minimap_tile_size,
                    self.minimap_tile_size,
                    self.minimap_tile_size
                )
                pygame.draw.rect(screen, MONSTER_COLOR, rect)
        
        px, py = player.get_grid_pos()
        rect = pygame.Rect(
            minimap_x + px * self.minimap_tile_size,
            minimap_y + py * self.minimap_tile_size,
            self.minimap_tile_size,
            self.minimap_tile_size
        )
        pygame.draw.rect(screen, PLAYER_COLOR, rect)
