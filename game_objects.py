import pygame
import random
import math
from config import (
    TILE_SIZE, PLAYER_COLOR, MONSTER_COLOR, KEY_COLOR, DOOR_COLOR,
    TRAP_COLOR, EXIT_COLOR, PLAYER_SPEED, MONSTER_SPEED, MONSTER_PATROL_SPEED
)


class Player:
    def __init__(self, x, y):
        self.grid_x = x
        self.grid_y = y
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.keys = 0
        self.alive = True
        
    def move(self, dx, dy, maze, doors):
        new_grid_x = self.grid_x + dx
        new_grid_y = self.grid_y + dy
        
        if 0 <= new_grid_x < len(maze[0]) and 0 <= new_grid_y < len(maze):
            if maze[new_grid_y][new_grid_x] == 0:
                door_at_pos = None
                for door in doors:
                    if door.grid_x == new_grid_x and door.grid_y == new_grid_y:
                        door_at_pos = door
                        break
                
                if door_at_pos and door_at_pos.locked:
                    if self.keys > 0:
                        self.keys -= 1
                        door_at_pos.locked = False
                else:
                    self.grid_x = new_grid_x
                    self.grid_y = new_grid_y
                    self.x = new_grid_x * TILE_SIZE
                    self.y = new_grid_y * TILE_SIZE
                    return True
        return False
    
    def draw(self, screen, offset_x, offset_y):
        rect = pygame.Rect(
            self.x + offset_x + 5,
            self.y + offset_y + 5,
            TILE_SIZE - 10,
            TILE_SIZE - 10
        )
        pygame.draw.rect(screen, PLAYER_COLOR, rect)
        pygame.draw.rect(screen, (255, 255, 255), rect, 2)
        
    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)


class Monster:
    def __init__(self, x, y):
        self.grid_x = x
        self.grid_y = y
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.patrol_directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        self.current_direction = random.choice(self.patrol_directions)
        self.chasing = False
        self.move_counter = 0
        self.move_interval = 30
        
    def move(self, maze, player):
        self.move_counter += 1
        if self.move_counter < self.move_interval:
            return
        
        self.move_counter = 0
        
        player_dist = abs(player.grid_x - self.grid_x) + abs(player.grid_y - self.grid_y)
        self.chasing = player_dist < 5
        
        if self.chasing:
            self._chase_player(maze, player)
        else:
            self._patrol(maze)
    
    def _chase_player(self, maze, player):
        dx = player.grid_x - self.grid_x
        dy = player.grid_y - self.grid_y
        
        directions = []
        if dx > 0:
            directions.append((1, 0))
        elif dx < 0:
            directions.append((-1, 0))
        if dy > 0:
            directions.append((0, 1))
        elif dy < 0:
            directions.append((0, -1))
        
        if not directions:
            return
        
        random.shuffle(directions)
        
        for move_dx, move_dy in directions:
            new_x = self.grid_x + move_dx
            new_y = self.grid_y + move_dy
            
            if 0 <= new_x < len(maze[0]) and 0 <= new_y < len(maze):
                if maze[new_y][new_x] == 0:
                    self.grid_x = new_x
                    self.grid_y = new_y
                    self.x = new_x * TILE_SIZE
                    self.y = new_y * TILE_SIZE
                    break
    
    def _patrol(self, maze):
        new_x = self.grid_x + self.current_direction[0]
        new_y = self.grid_y + self.current_direction[1]
        
        if (0 <= new_x < len(maze[0]) and 0 <= new_y < len(maze) and
            maze[new_y][new_x] == 0):
            self.grid_x = new_x
            self.grid_y = new_y
            self.x = new_x * TILE_SIZE
            self.y = new_y * TILE_SIZE
        else:
            valid_directions = []
            for dx, dy in self.patrol_directions:
                test_x = self.grid_x + dx
                test_y = self.grid_y + dy
                if (0 <= test_x < len(maze[0]) and 0 <= test_y < len(maze) and
                    maze[test_y][test_x] == 0):
                    valid_directions.append((dx, dy))
            
            if valid_directions:
                self.current_direction = random.choice(valid_directions)
    
    def draw(self, screen, offset_x, offset_y):
        rect = pygame.Rect(
            self.x + offset_x + 5,
            self.y + offset_y + 5,
            TILE_SIZE - 10,
            TILE_SIZE - 10
        )
        pygame.draw.rect(screen, MONSTER_COLOR, rect)
        
        eye_color = (255, 255, 255)
        eye_rect1 = pygame.Rect(
            self.x + offset_x + 12,
            self.y + offset_y + 12,
            6, 6
        )
        eye_rect2 = pygame.Rect(
            self.x + offset_x + 22,
            self.y + offset_y + 12,
            6, 6
        )
        pygame.draw.rect(screen, eye_color, eye_rect1)
        pygame.draw.rect(screen, eye_color, eye_rect2)
        
    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)


class Key:
    def __init__(self, x, y):
        self.grid_x = x
        self.grid_y = y
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.collected = False
        
    def draw(self, screen, offset_x, offset_y):
        if not self.collected:
            center_x = self.x + offset_x + TILE_SIZE // 2
            center_y = self.y + offset_y + TILE_SIZE // 2
            pygame.draw.circle(screen, KEY_COLOR, (center_x, center_y), 12)
            pygame.draw.circle(screen, (200, 200, 0), (center_x, center_y), 8)
            
    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)


class Door:
    def __init__(self, x, y):
        self.grid_x = x
        self.grid_y = y
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.locked = True
        
    def draw(self, screen, offset_x, offset_y):
        if self.locked:
            rect = pygame.Rect(
                self.x + offset_x + 5,
                self.y + offset_y + 5,
                TILE_SIZE - 10,
                TILE_SIZE - 10
            )
            pygame.draw.rect(screen, DOOR_COLOR, rect)
            
            center_x = self.x + offset_x + TILE_SIZE // 2
            center_y = self.y + offset_y + TILE_SIZE // 2
            pygame.draw.rect(screen, KEY_COLOR, (center_x - 5, center_y - 8, 10, 16))
        else:
            rect = pygame.Rect(
                self.x + offset_x + 10,
                self.y + offset_y + 10,
                TILE_SIZE - 20,
                TILE_SIZE - 20
            )
            pygame.draw.rect(screen, (100, 100, 100), rect)
            
    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)


class Trap:
    def __init__(self, x, y):
        self.grid_x = x
        self.grid_y = y
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        self.triggered = False
        self.anim_frame = 0
        
    def update_animation(self):
        self.anim_frame = (self.anim_frame + 1) % 60
        
    def draw(self, screen, offset_x, offset_y):
        if not self.triggered:
            center_x = self.x + offset_x + TILE_SIZE // 2
            center_y = self.y + offset_y + TILE_SIZE // 2
            
            glow_intensity = abs(math.sin(self.anim_frame * 0.1))
            glow_size = int(16 + glow_intensity * 4)
            
            pygame.draw.circle(screen, (80, 0, 80), (center_x, center_y), glow_size)
            
            pygame.draw.circle(screen, TRAP_COLOR, (center_x, center_y), 14)
            pygame.draw.circle(screen, (200, 0, 200), (center_x, center_y), 10)
            
            spike_length = 8
            for angle in range(0, 360, 45):
                rad = math.radians(angle)
                inner_radius = 10
                outer_radius = inner_radius + spike_length
                
                inner_x = center_x + math.cos(rad) * inner_radius
                inner_y = center_y + math.sin(rad) * inner_radius
                outer_x = center_x + math.cos(rad) * outer_radius
                outer_y = center_y + math.sin(rad) * outer_radius
                
                pygame.draw.line(screen, TRAP_COLOR, 
                               (int(inner_x), int(inner_y)), 
                               (int(outer_x), int(outer_y)), 3)
            
            warn_color = (255, 100, 100) if glow_intensity > 0.7 else (255, 255, 255)
            pygame.draw.line(screen, warn_color, 
                           (center_x - 5, center_y - 5), 
                           (center_x + 5, center_y + 5), 2)
            pygame.draw.line(screen, warn_color, 
                           (center_x + 5, center_y - 5), 
                           (center_x - 5, center_y + 5), 2)
            
    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)


class Exit:
    def __init__(self, x, y):
        self.grid_x = x
        self.grid_y = y
        self.x = x * TILE_SIZE
        self.y = y * TILE_SIZE
        
    def draw(self, screen, offset_x, offset_y):
        rect = pygame.Rect(
            self.x + offset_x + 5,
            self.y + offset_y + 5,
            TILE_SIZE - 10,
            TILE_SIZE - 10
        )
        pygame.draw.rect(screen, EXIT_COLOR, rect)
        pygame.draw.rect(screen, (255, 255, 255), rect, 2)
        
        center_x = self.x + offset_x + TILE_SIZE // 2
        center_y = self.y + offset_y + TILE_SIZE // 2
        font = pygame.font.SysFont(None, 24)
        text = font.render("E", True, (0, 0, 0))
        text_rect = text.get_rect(center=(center_x, center_y))
        screen.blit(text, text_rect)
        
    def get_grid_pos(self):
        return (self.grid_x, self.grid_y)
