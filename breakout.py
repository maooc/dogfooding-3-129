import pygame
import sys
import random

pygame.init()

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

DARK_BLUE = (20, 30, 60)
WHITE = (255, 255, 255)
LIGHT_BLUE = (100, 180, 255)
LIGHT_GREEN = (100, 255, 150)
LIGHT_YELLOW = (255, 255, 150)
LIGHT_PINK = (255, 180, 200)
LIGHT_ORANGE = (255, 200, 100)

BRICK_COLORS = [
    (255, 100, 100),
    (255, 150, 100),
    (255, 200, 100),
    (200, 255, 100),
    (100, 255, 150),
    (100, 200, 255),
]

PADDLE_WIDTH = 120
PADDLE_HEIGHT = 15
PADDLE_SPEED = 8
PADDLE_COLOR = LIGHT_BLUE

BALL_RADIUS = 10
BALL_SPEED = 6
BALL_COLOR = WHITE

BRICK_ROWS = 6
BRICK_COLS = 10
BRICK_WIDTH = 70
BRICK_HEIGHT = 25
BRICK_MARGIN = 5
BRICK_TOP_OFFSET = 60
BRICK_LEFT_OFFSET = (SCREEN_WIDTH - (BRICK_COLS * (BRICK_WIDTH + BRICK_MARGIN) - BRICK_MARGIN)) // 2

SCORE_PER_BRICK = 10
INITIAL_LIVES = 3

FONT_SIZE = 28

class Paddle:
    def __init__(self):
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.x = (SCREEN_WIDTH - self.width) // 2
        self.y = SCREEN_HEIGHT - 50
        self.speed = PADDLE_SPEED
        self.color = PADDLE_COLOR
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    
    def move(self, direction):
        if direction == 'left':
            self.x -= self.speed
        elif direction == 'right':
            self.x += self.speed
        
        if self.x < 0:
            self.x = 0
        if self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width
        
        self.rect.x = self.x
    
    def move_to_mouse(self, mouse_x):
        self.x = mouse_x - self.width // 2
        if self.x < 0:
            self.x = 0
        if self.x > SCREEN_WIDTH - self.width:
            self.x = SCREEN_WIDTH - self.width
        self.rect.x = self.x
    
    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=5)

class Ball:
    def __init__(self):
        self.radius = BALL_RADIUS
        self.reset()
        self.color = BALL_COLOR
    
    def reset(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT - 100
        angle = random.uniform(-45, 45)
        self.dx = BALL_SPEED * (1 if random.random() > 0.5 else -1)
        self.dy = -BALL_SPEED
    
    def move(self):
        self.x += self.dx
        self.y += self.dy
        
        if self.x - self.radius <= 0:
            self.x = self.radius
            self.dx = abs(self.dx)
        if self.x + self.radius >= SCREEN_WIDTH:
            self.x = SCREEN_WIDTH - self.radius
            self.dx = -abs(self.dx)
        if self.y - self.radius <= 0:
            self.y = self.radius
            self.dy = abs(self.dy)
    
    def draw(self, screen):
        pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, LIGHT_GREEN, (int(self.x - 3), int(self.y - 3)), self.radius // 3)
    
    def get_rect(self):
        return pygame.Rect(self.x - self.radius, self.y - self.radius, self.radius * 2, self.radius * 2)

class Brick:
    def __init__(self, x, y, color):
        self.width = BRICK_WIDTH
        self.height = BRICK_HEIGHT
        self.x = x
        self.y = y
        self.color = color
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.alive = True
    
    def draw(self, screen):
        if self.alive:
            pygame.draw.rect(screen, self.color, self.rect, border_radius=3)
            pygame.draw.rect(screen, WHITE, self.rect, 1, border_radius=3)

class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("弹球打砖块 - Breakout Game")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, FONT_SIZE)
        self.large_font = pygame.font.Font(None, 56)
        self.reset_game()
    
    def reset_game(self):
        self.paddle = Paddle()
        self.ball = Ball()
        self.bricks = []
        self.score = 0
        self.lives = INITIAL_LIVES
        self.game_over = False
        self.game_won = False
        self.bricks_destroyed = 0
        
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x = BRICK_LEFT_OFFSET + col * (BRICK_WIDTH + BRICK_MARGIN)
                y = BRICK_TOP_OFFSET + row * (BRICK_HEIGHT + BRICK_MARGIN)
                color = BRICK_COLORS[row % len(BRICK_COLORS)]
                brick = Brick(x, y, color)
                self.bricks.append(brick)
    
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    if self.game_over or self.game_won:
                        self.reset_game()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.game_over or self.game_won:
                    self.reset_game()
        return True
    
    def update(self):
        if self.game_over or self.game_won:
            return
        
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.paddle.move('left')
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.paddle.move('right')
        
        mouse_x, _ = pygame.mouse.get_pos()
        self.paddle.move_to_mouse(mouse_x)
        
        self.ball.move()
        
        if self.ball.y + self.ball.radius >= self.paddle.y:
            if self.paddle.rect.left <= self.ball.x <= self.paddle.rect.right:
                if self.ball.dy > 0:
                    self.ball.y = self.paddle.y - self.ball.radius
                    self.ball.dy = -abs(self.ball.dy)
                    
                    hit_pos = (self.ball.x - self.paddle.rect.centerx) / (self.paddle.width / 2)
                    self.ball.dx = hit_pos * BALL_SPEED * 1.5
        
        if self.ball.y + self.ball.radius >= SCREEN_HEIGHT:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                self.ball.reset()
        
        ball_rect = self.ball.get_rect()
        for brick in self.bricks:
            if brick.alive and ball_rect.colliderect(brick.rect):
                brick.alive = False
                self.score += SCORE_PER_BRICK
                self.bricks_destroyed += 1
                
                overlap_left = ball_rect.right - brick.rect.left
                overlap_right = brick.rect.right - ball_rect.left
                overlap_top = ball_rect.bottom - brick.rect.top
                overlap_bottom = brick.rect.bottom - ball_rect.top
                
                min_overlap_x = min(overlap_left, overlap_right)
                min_overlap_y = min(overlap_top, overlap_bottom)
                
                if min_overlap_x < min_overlap_y:
                    self.ball.dx = -self.ball.dx
                else:
                    self.ball.dy = -self.ball.dy
                
                break
        
        all_destroyed = all(not brick.alive for brick in self.bricks)
        if all_destroyed:
            self.game_won = True
    
    def draw(self):
        self.screen.fill(DARK_BLUE)
        
        for brick in self.bricks:
            brick.draw(self.screen)
        
        self.paddle.draw(self.screen)
        self.ball.draw(self.screen)
        
        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH - 150, 15))
        
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (20, 15))
        
        bricks_text = self.font.render(f"Bricks: {self.bricks_destroyed}/{len(self.bricks)}", True, WHITE)
        self.screen.blit(bricks_text, (SCREEN_WIDTH // 2 - 60, 15))
        
        if self.game_over:
            self.draw_game_over()
        elif self.game_won:
            self.draw_victory()
        
        pygame.display.flip()
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.large_font.render("GAME OVER", True, (255, 100, 100))
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, text_rect)
        
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 10))
        self.screen.blit(score_text, score_rect)
        
        restart_text = self.font.render("Press SPACE or Click to Restart", True, LIGHT_GREEN)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(restart_text, restart_rect)
    
    def draw_victory(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 50, 0))
        self.screen.blit(overlay, (0, 0))
        
        victory_text = self.large_font.render("VICTORY!", True, LIGHT_GREEN)
        text_rect = victory_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 30))
        self.screen.blit(victory_text, text_rect)
        
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        restart_text = self.font.render("Press SPACE or Click to Play Again", True, WHITE)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 70))
        self.screen.blit(restart_text, restart_rect)
    
    def run(self):
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = Game()
    game.run()
