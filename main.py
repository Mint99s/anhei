import pygame
import sys
import time
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, TILE_SIZE, TIME_LIMIT,
    WALL_COLOR, FLOOR_COLOR, BLACK, WHITE, RED, GREEN, YELLOW, BLUE
)
from maze_generator import MazeGenerator
from game_objects import Player, Monster, Key, Door, Trap, Exit
from vision_system import VisionSystem
from minimap import Minimap


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Maze Escape - Dark Vision")
        self.clock = pygame.time.Clock()
        
        chinese_fonts = ['simhei', 'microsoftyahei', 'msyh', 'stkaiti', 'simsun']
        self.font = None
        self.large_font = None
        
        for font_name in chinese_fonts:
            try:
                self.font = pygame.font.SysFont(font_name, 28)
                self.large_font = pygame.font.SysFont(font_name, 56)
                test_text = self.font.render("测试", True, WHITE)
                break
            except:
                continue
        
        if self.font is None:
            self.font = pygame.font.SysFont(None, 32)
            self.large_font = pygame.font.SysFont(None, 64)
        
        self.running = True
        self.game_over = False
        self.game_won = False
        self.game_started = False
        
        self.init_game()
        
    def init_game(self):
        maze_gen = MazeGenerator()
        self.maze = maze_gen.generate()
        game_objects = maze_gen.generate_game_objects(self.maze)
        
        player_pos = game_objects['player']
        self.player = Player(player_pos[0], player_pos[1])
        
        exit_pos = game_objects['exit']
        self.exit = Exit(exit_pos[0], exit_pos[1])
        
        self.keys = []
        for pos in game_objects['keys']:
            self.keys.append(Key(pos[0], pos[1]))
        
        self.doors = []
        for pos in game_objects['doors']:
            self.doors.append(Door(pos[0], pos[1]))
        
        self.traps = []
        for pos in game_objects['traps']:
            self.traps.append(Trap(pos[0], pos[1]))
        
        self.monsters = []
        for pos in game_objects['monsters']:
            self.monsters.append(Monster(pos[0], pos[1]))
        
        self.vision_system = VisionSystem(self.maze)
        self.minimap = Minimap(self.maze)
        
        self.time_left = TIME_LIMIT
        self.last_time = time.time()
        
        self.game_over = False
        self.game_won = False
        self.game_started = True
        
    def calculate_offset(self):
        player_center_x = self.player.x + TILE_SIZE // 2
        player_center_y = self.player.y + TILE_SIZE // 2
        
        offset_x = SCREEN_WIDTH // 2 - player_center_x
        offset_y = SCREEN_HEIGHT // 2 - player_center_y
        
        max_offset_x = 0
        max_offset_y = 0
        min_offset_x = SCREEN_WIDTH - len(self.maze[0]) * TILE_SIZE
        min_offset_y = SCREEN_HEIGHT - len(self.maze) * TILE_SIZE
        
        offset_x = max(min(offset_x, max_offset_x), min_offset_x)
        offset_y = max(min(offset_y, max_offset_y), min_offset_y)
        
        return offset_x, offset_y
    
    def update_timer(self):
        current_time = time.time()
        if current_time - self.last_time >= 1:
            self.time_left -= 1
            self.last_time = current_time
            
            if self.time_left <= 0:
                self.game_over = True
    
    def check_collisions(self):
        player_pos = self.player.get_grid_pos()
        
        for key in self.keys:
            if not key.collected and key.get_grid_pos() == player_pos:
                key.collected = True
                self.player.keys += 1
        
        for trap in self.traps:
            if not trap.triggered and trap.get_grid_pos() == player_pos:
                trap.triggered = True
                self.player.alive = False
                self.game_over = True
        
        for monster in self.monsters:
            if monster.get_grid_pos() == player_pos:
                self.player.alive = False
                self.game_over = True
        
        if self.exit.get_grid_pos() == player_pos:
            has_doors_locked = any(door.locked for door in self.doors)
            if not has_doors_locked:
                self.game_won = True
                self.game_over = True
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if self.game_over:
                    if event.key == pygame.K_r:
                        self.init_game()
                        return
                    elif event.key == pygame.K_q:
                        self.running = False
                        pygame.quit()
                        sys.exit()
                
                if not self.game_over:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        self.player.move(0, -1, self.maze, self.doors)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        self.player.move(0, 1, self.maze, self.doors)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        self.player.move(-1, 0, self.maze, self.doors)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        self.player.move(1, 0, self.maze, self.doors)
    
    def update(self):
        if not self.game_over:
            self.update_timer()
            
            player_pos = self.player.get_grid_pos()
            self.vision_system.update_visibility(player_pos)
            self.minimap.update_explored(self.vision_system.visible_tiles)
            
            for monster in self.monsters:
                monster.move(self.maze, self.player)
            
            for trap in self.traps:
                trap.update_animation()
            
            self.check_collisions()
    
    def draw(self):
        self.screen.fill(BLACK)
        
        offset_x, offset_y = self.calculate_offset()
        
        for y in range(len(self.maze)):
            for x in range(len(self.maze[0])):
                if self.vision_system.is_visible(x, y):
                    rect = pygame.Rect(
                        x * TILE_SIZE + offset_x,
                        y * TILE_SIZE + offset_y,
                        TILE_SIZE,
                        TILE_SIZE
                    )
                    if self.maze[y][x] == 1:
                        pygame.draw.rect(self.screen, WALL_COLOR, rect)
                    else:
                        pygame.draw.rect(self.screen, FLOOR_COLOR, rect)
        
        if self.vision_system.is_visible(self.exit.grid_x, self.exit.grid_y):
            self.exit.draw(self.screen, offset_x, offset_y)
        
        for door in self.doors:
            if self.vision_system.is_visible(door.grid_x, door.grid_y):
                door.draw(self.screen, offset_x, offset_y)
        
        for key in self.keys:
            if not key.collected and self.vision_system.is_visible(key.grid_x, key.grid_y):
                key.draw(self.screen, offset_x, offset_y)
        
        for trap in self.traps:
            if not trap.triggered and self.vision_system.is_visible(trap.grid_x, trap.grid_y):
                trap.draw(self.screen, offset_x, offset_y)
        
        for monster in self.monsters:
            if self.vision_system.is_visible(monster.grid_x, monster.grid_y):
                monster.draw(self.screen, offset_x, offset_y)
        
        if self.vision_system.is_visible(self.player.grid_x, self.player.grid_y):
            self.player.draw(self.screen, offset_x, offset_y)
        
        self.vision_system.draw_fog(self.screen, offset_x, offset_y)
        
        self.minimap.draw(
            self.screen, 
            self.player, 
            self.monsters, 
            self.keys, 
            self.doors, 
            self.traps, 
            self.exit.get_grid_pos(),
            self.vision_system.visible_tiles
        )
        
        self.draw_ui()
        
        if self.game_over:
            self.draw_game_over()
        
        pygame.display.flip()
    
    def draw_ui(self):
        time_text = self.font.render(f"时间: {self.time_left}秒", True, WHITE)
        self.screen.blit(time_text, (SCREEN_WIDTH - 180, 10))
        
        keys_text = self.font.render(f"钥匙: {self.player.keys}", True, YELLOW)
        self.screen.blit(keys_text, (SCREEN_WIDTH - 180, 50))
        
        door_count = sum(1 for door in self.doors if door.locked)
        doors_text = self.font.render(f"锁门: {door_count}", True, BLUE)
        self.screen.blit(doors_text, (SCREEN_WIDTH - 180, 90))
        
        instruction_text = self.font.render("WASD或方向键移动 | R重新开始", True, WHITE)
        self.screen.blit(instruction_text, (10, SCREEN_HEIGHT - 40))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        if self.game_won:
            title_text = self.large_font.render("恭喜通关！", True, GREEN)
        else:
            title_text = self.large_font.render("游戏结束", True, RED)
        
        title_rect = title_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(title_text, title_rect)
        
        if self.game_won:
            result_text = self.font.render(f"剩余时间: {self.time_left}秒", True, WHITE)
        else:
            if self.time_left <= 0:
                result_text = self.font.render("时间耗尽！", True, RED)
            elif not self.player.alive:
                result_text = self.font.render("你被杀死了！", True, RED)
            else:
                result_text = self.font.render("游戏结束！", True, RED)
        
        result_rect = result_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(result_text, result_rect)
        
        restart_text = self.font.render("按 R 重新开始", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(restart_text, restart_rect)
        
        quit_text = self.font.render("按 Q 退出游戏", True, WHITE)
        quit_rect = quit_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 100))
        self.screen.blit(quit_text, quit_rect)
    
    def run(self):
        while self.running:
            self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(60)


if __name__ == "__main__":
    game = Game()
    game.run()
