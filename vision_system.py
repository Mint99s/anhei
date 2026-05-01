import pygame
import math
from config import TILE_SIZE, VIEW_RADIUS, FOG_COLOR


class VisionSystem:
    def __init__(self, maze):
        self.maze = maze
        self.view_radius = VIEW_RADIUS
        self.visible_tiles = set()
        
    def update_visibility(self, player_pos):
        self.visible_tiles = set()
        px, py = player_pos
        
        for dy in range(-self.view_radius, self.view_radius + 1):
            for dx in range(-self.view_radius, self.view_radius + 1):
                dist = math.sqrt(dx * dx + dy * dy)
                if dist <= self.view_radius:
                    tx, ty = px + dx, py + dy
                    if 0 <= ty < len(self.maze) and 0 <= tx < len(self.maze[0]):
                        if self._has_line_of_sight(px, py, tx, ty):
                            self.visible_tiles.add((tx, ty))
    
    def _has_line_of_sight(self, x1, y1, x2, y2):
        dx = abs(x2 - x1)
        dy = abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx - dy
        
        x, y = x1, y1
        
        while True:
            if x == x2 and y == y2:
                return True
            
            if self.maze[y][x] == 1:
                return False
            
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy
    
    def is_visible(self, grid_x, grid_y):
        return (grid_x, grid_y) in self.visible_tiles
    
    def draw_fog(self, screen, offset_x, offset_y):
        for y in range(len(self.maze)):
            for x in range(len(self.maze[0])):
                if not self.is_visible(x, y):
                    rect = pygame.Rect(
                        x * TILE_SIZE + offset_x,
                        y * TILE_SIZE + offset_y,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    pygame.draw.rect(screen, FOG_COLOR, rect)
    
    def draw_vision_edge(self, screen, offset_x, offset_y):
        pass
