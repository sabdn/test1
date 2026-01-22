import pygame
import sys
import random
import math

# Initialize pygame
pygame.init()

# Game constants
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
GRID_SIZE = 20
GRID_WIDTH = WINDOW_WIDTH // GRID_SIZE
GRID_HEIGHT = WINDOW_HEIGHT // GRID_SIZE

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (0, 255, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
LIGHT_GRAY = (200, 200, 200)
DARK_GREEN = (0, 200, 0)

# Game modes
MODE_MENU = 0
MODE_CLASSIC = 1
MODE_NO_WALLS = 2
MODE_HUNGER = 3
MODE_TIME_ATTACK = 4

class Snake:
    def __init__(self):
        self.reset()
        
    def reset(self):
        self.length = 3
        self.positions = [(GRID_WIDTH // 2, GRID_HEIGHT // 2)]
        self.direction = random.choice([(0, 1), (0, -1), (1, 0), (-1, 0)])
        self.score = 0
        self.grow_to = 3
        self.speed = 10  # frames per move
        
    def get_head_position(self):
        return self.positions[0]
    
    def update(self, mode):
        head = self.get_head_position()
        x, y = self.direction
        new_position = (((head[0] + x) % GRID_WIDTH), ((head[1] + y) % GRID_HEIGHT))
        
        # Wall collision in classic mode
        if mode == MODE_CLASSIC:
            if (new_position[0] < 0 or new_position[0] >= GRID_WIDTH or 
                new_position[1] < 0 or new_position[1] >= GRID_HEIGHT):
                return False  # Game over
        
        # Self collision
        if new_position in self.positions[1:]:
            return False  # Game over
            
        self.positions.insert(0, new_position)
        
        if len(self.positions) > self.grow_to:
            self.positions.pop()
            
        return True
    
    def render(self, surface):
        for i, pos in enumerate(self.positions):
            rect = pygame.Rect((pos[0] * GRID_SIZE, pos[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
            color = GREEN if i == 0 else DARK_GREEN  # Head is brighter green
            pygame.draw.rect(surface, color, rect)
            pygame.draw.rect(surface, BLACK, rect, 1)

class Food:
    def __init__(self):
        self.position = (0, 0)
        self.randomize_position()
        
    def randomize_position(self):
        self.position = (random.randint(0, GRID_WIDTH - 1), random.randint(0, GRID_HEIGHT - 1))
    
    def render(self, surface):
        rect = pygame.Rect((self.position[0] * GRID_SIZE, self.position[1] * GRID_SIZE), (GRID_SIZE, GRID_SIZE))
        pygame.draw.rect(surface, RED, rect)
        pygame.draw.rect(surface, BLACK, rect, 1)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("Google-Style Snake Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont(None, 36)
        self.small_font = pygame.font.SysFont(None, 24)
        self.snake = Snake()
        self.food = Food()
        self.mode = MODE_MENU
        self.game_over = False
        self.frame_count = 0
        self.hunger_points = 0
        self.time_left = 30  # For time attack mode
        self.start_time = 0
        
    def draw_menu(self):
        self.screen.fill(BLACK)
        
        title = self.font.render("GOOGLE SNAKE GAME", True, WHITE)
        title_rect = title.get_rect(center=(WINDOW_WIDTH//2, 100))
        self.screen.blit(title, title_rect)
        
        modes = [
            ("Classic Mode", MODE_CLASSIC),
            ("No Walls Mode", MODE_NO_WALLS),
            ("Hunger Mode", MODE_HUNGER),
            ("Time Attack Mode", MODE_TIME_ATTACK)
        ]
        
        for i, (text, mode_value) in enumerate(modes):
            color = LIGHT_GRAY if self.mode != MODE_MENU or i != selected_option else WHITE
            text_surface = self.font.render(text, True, color)
            text_rect = text_surface.get_rect(center=(WINDOW_WIDTH//2, 200 + i * 60))
            self.screen.blit(text_surface, text_rect)
        
        # Highlight selected option with an arrow
        if self.mode == MODE_MENU:
            arrow = self.font.render(">", True, WHITE)
            arrow_rect = arrow.get_rect(right=WINDOW_WIDTH//2 - 10, centery=200 + selected_option * 60)
            self.screen.blit(arrow, arrow_rect)
        
        # Instructions
        instructions = [
            "Use ARROW KEYS to move",
            "Press ENTER to select",
            "Press ESC to return to menu"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_surface = self.small_font.render(instruction, True, GRAY)
            inst_rect = inst_surface.get_rect(center=(WINDOW_WIDTH//2, WINDOW_HEIGHT - 60 + i * 25))
            self.screen.blit(inst_surface, inst_rect)
    
    def draw_game(self):
        self.screen.fill(BLACK)
        
        # Draw grid
        for x in range(0, WINDOW_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, (30, 30, 30), (x, 0), (x, WINDOW_HEIGHT))
        for y in range(0, WINDOW_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, (30, 30, 30), (0, y), (WINDOW_WIDTH, y))
        
        self.snake.render(self.screen)
        self.food.render(self.screen)
        
        # Draw score
        score_text = self.font.render(f"Score: {self.snake.score}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        
        # Draw mode indicator
        mode_names = ["", "CLASSIC", "NO WALLS", "HUNGER", "TIME ATTACK"]
        mode_text = self.font.render(f"Mode: {mode_names[self.mode]}", True, WHITE)
        self.screen.blit(mode_text, (WINDOW_WIDTH - mode_text.get_width() - 10, 10))
        
        # Draw additional info based on mode
        if self.mode == MODE_HUNGER:
            hunger_text = self.small_font.render(f"Hunger Points: {self.hunger_points}", True, WHITE)
            self.screen.blit(hunger_text, (10, 50))
        elif self.mode == MODE_TIME_ATTACK:
            time_text = self.small_font.render(f"Time Left: {int(self.time_left)}s", True, WHITE)
            self.screen.blit(time_text, (WINDOW_WIDTH - time_text.get_width() - 10, 50))
    
    def draw_game_over(self):
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill(BLACK)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.font.render("GAME OVER", True, RED)
        score_text = self.font.render(f"Final Score: {self.snake.score}", True, WHITE)
        restart_text = self.font.render("Press R to Restart or ESC for Menu", True, WHITE)
        
        self.screen.blit(game_over_text, (WINDOW_WIDTH//2 - game_over_text.get_width()//2, WINDOW_HEIGHT//2 - 60))
        self.screen.blit(score_text, (WINDOW_WIDTH//2 - score_text.get_width()//2, WINDOW_HEIGHT//2))
        self.screen.blit(restart_text, (WINDOW_WIDTH//2 - restart_text.get_width()//2, WINDOW_HEIGHT//2 + 60))
    
    def handle_classic_collision(self):
        # Check if snake ate food
        if self.snake.get_head_position() == self.food.position:
            self.snake.grow_to += 1
            self.snake.score += 10
            self.food.randomize_position()
            # Make sure food doesn't appear on snake
            while self.food.position in self.snake.positions:
                self.food.randomize_position()
    
    def handle_no_walls_collision(self):
        # Same as classic but snake wraps around
        if self.snake.get_head_position() == self.food.position:
            self.snake.grow_to += 1
            self.snake.score += 10
            self.food.randomize_position()
            # Make sure food doesn't appear on snake
            while self.food.position in self.snake.positions:
                self.food.randomize_position()
    
    def handle_hunger_collision(self):
        # In hunger mode, snake loses length over time
        if self.snake.grow_to > 3:
            self.hunger_points += 1
            if self.hunger_points % 10 == 0:  # Every 10 points, snake shrinks slightly
                if self.snake.grow_to > 3:
                    self.snake.grow_to -= 1
        
        if self.snake.get_head_position() == self.food.position:
            self.snake.grow_to += 3  # More growth in hunger mode
            self.snake.score += 15
            self.food.randomize_position()
            # Make sure food doesn't appear on snake
            while self.food.position in self.snake.positions:
                self.food.randomize_position()
    
    def handle_time_attack(self):
        # Time decreases over time, food gives extra time
        elapsed = (pygame.time.get_ticks() - self.start_time) / 1000
        self.time_left = max(0, 30 - elapsed)
        
        if self.time_left <= 0:
            self.game_over = True
            return
            
        if self.snake.get_head_position() == self.food.position:
            self.snake.grow_to += 1
            self.snake.score += 20  # Higher score in time attack
            self.time_left = min(30, self.time_left + 5)  # Add 5 seconds
            self.food.randomize_position()
            # Make sure food doesn't appear on snake
            while self.food.position in self.snake.positions:
                self.food.randomize_position()
    
    def run(self):
        global selected_option
        selected_option = 0  # Selected menu option
        
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                
                if event.type == pygame.KEYDOWN:
                    if self.mode == MODE_MENU:
                        if event.key == pygame.K_UP:
                            selected_option = (selected_option - 1) % 4
                        elif event.key == pygame.K_DOWN:
                            selected_option = (selected_option + 1) % 4
                        elif event.key == pygame.K_RETURN:
                            self.mode = selected_option + 1  # Modes start from 1
                            self.snake.reset()
                            self.food.randomize_position()
                            self.game_over = False
                            self.hunger_points = 0
                            self.time_left = 30
                            self.start_time = pygame.time.get_ticks()
                        elif event.key == pygame.K_ESCAPE:
                            pygame.quit()
                            sys.exit()
                    
                    elif self.mode != MODE_MENU and not self.game_over:
                        if event.key == pygame.K_UP and self.snake.direction != (0, 1):
                            self.snake.direction = (0, -1)
                        elif event.key == pygame.K_DOWN and self.snake.direction != (0, -1):
                            self.snake.direction = (0, 1)
                        elif event.key == pygame.K_LEFT and self.snake.direction != (1, 0):
                            self.snake.direction = (-1, 0)
                        elif event.key == pygame.K_RIGHT and self.snake.direction != (-1, 0):
                            self.snake.direction = (1, 0)
                        elif event.key == pygame.K_ESCAPE:
                            self.mode = MODE_MENU
                            self.game_over = False
                    
                    elif self.game_over:
                        if event.key == pygame.K_r:
                            self.snake.reset()
                            self.food.randomize_position()
                            self.game_over = False
                            self.hunger_points = 0
                            self.time_left = 30
                            self.start_time = pygame.time.get_ticks()
                        elif event.key == pygame.K_ESCAPE:
                            self.mode = MODE_MENU
                            self.game_over = False
            
            if self.mode == MODE_MENU:
                self.draw_menu()
            else:
                if not self.game_over:
                    # Update game state based on mode
                    self.frame_count += 1
                    if self.frame_count >= self.snake.speed:
                        self.frame_count = 0
                        
                        # Handle movement and collisions based on mode
                        if not self.snake.update(self.mode):
                            self.game_over = True
                        
                        if self.mode == MODE_CLASSIC:
                            self.handle_classic_collision()
                        elif self.mode == MODE_NO_WALLS:
                            self.handle_no_walls_collision()
                        elif self.mode == MODE_HUNGER:
                            self.handle_hunger_collision()
                        elif self.mode == MODE_TIME_ATTACK:
                            self.handle_time_attack()
                
                self.draw_game()
                
                if self.game_over:
                    self.draw_game_over()
            
            pygame.display.flip()
            self.clock.tick(60)

# Run the game
if __name__ == "__main__":
    game = Game()
    game.run()