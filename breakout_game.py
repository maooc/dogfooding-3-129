import pygame
import sys
import random

# 初始化 Pygame
pygame.init()

# 游戏窗口设置
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# 颜色定义
DARK_BLUE = (20, 30, 60)
WHITE = (255, 255, 255)
LIGHT_GRAY = (200, 200, 200)
PADDLE_COLOR = (180, 220, 255)
BALL_COLOR = (255, 255, 200)

# 砖块颜色（每行不同颜色）
BRICK_COLORS = [
    (255, 100, 100),  # 红色
    (255, 180, 100),  # 橙色
    (255, 255, 100),  # 黄色
    (100, 255, 100),  # 绿色
    (100, 200, 255),  # 蓝色
    (200, 100, 255),  # 紫色
]

# 游戏对象尺寸
PADDLE_WIDTH = 100
PADDLE_HEIGHT = 15
PADDLE_SPEED = 8

BALL_SIZE = 12
BALL_SPEED = 5

BRICK_WIDTH = 75
BRICK_HEIGHT = 25
BRICK_ROWS = 6
BRICK_COLS = 10
BRICK_PADDING = 5
BRICK_OFFSET_TOP = 50
BRICK_OFFSET_LEFT = (SCREEN_WIDTH - (BRICK_COLS * (BRICK_WIDTH + BRICK_PADDING))) // 2


class Paddle:
    def __init__(self):
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.x = (SCREEN_WIDTH - self.width) // 2
        self.y = SCREEN_HEIGHT - 40
        self.speed = PADDLE_SPEED
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move(self, direction):
        self.x += direction * self.speed
        # 限制在屏幕内
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        self.rect.x = self.x

    def set_position(self, x):
        self.x = x - self.width // 2
        self.x = max(0, min(SCREEN_WIDTH - self.width, self.x))
        self.rect.x = self.x

    def draw(self, screen):
        pygame.draw.rect(screen, PADDLE_COLOR, self.rect, border_radius=5)
        pygame.draw.rect(screen, WHITE, self.rect, width=2, border_radius=5)


class Ball:
    def __init__(self):
        self.size = BALL_SIZE
        self.reset()

    def reset(self):
        self.x = SCREEN_WIDTH // 2
        self.y = SCREEN_HEIGHT // 2
        # 随机初始方向，确保不会水平或垂直运动
        angle = random.uniform(30, 60)
        if random.choice([True, False]):
            angle = 180 - angle
        if random.choice([True, False]):
            angle = -angle
        
        rad = angle * 3.14159 / 180
        self.vx = BALL_SPEED * (random.choice([-1, 1]))
        self.vy = -abs(BALL_SPEED)
        self.rect = pygame.Rect(self.x - self.size // 2, self.y - self.size // 2, self.size, self.size)
        self.active = True

    def move(self):
        if not self.active:
            return
        
        self.x += self.vx
        self.y += self.vy
        self.rect.centerx = self.x
        self.rect.centery = self.y

        # 左右墙壁碰撞
        if self.x <= self.size // 2 or self.x >= SCREEN_WIDTH - self.size // 2:
            self.vx = -self.vx
            self.x = max(self.size // 2, min(SCREEN_WIDTH - self.size // 2, self.x))
        
        # 顶部墙壁碰撞
        if self.y <= self.size // 2:
            self.vy = -self.vy
            self.y = self.size // 2

    def draw(self, screen):
        if self.active:
            pygame.draw.circle(screen, BALL_COLOR, (int(self.x), int(self.y)), self.size // 2)
            pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), self.size // 2, width=2)

    def is_out(self):
        return self.y > SCREEN_HEIGHT + self.size


class Brick:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x, y, BRICK_WIDTH, BRICK_HEIGHT)
        self.color = color
        self.active = True

    def draw(self, screen):
        if self.active:
            pygame.draw.rect(screen, self.color, self.rect, border_radius=3)
            pygame.draw.rect(screen, WHITE, self.rect, width=1, border_radius=3)
            # 添加高光效果
            highlight = pygame.Rect(self.rect.x + 2, self.rect.y + 2, self.rect.width - 4, 4)
            pygame.draw.rect(screen, (255, 255, 255, 100), highlight, border_radius=2)


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("弹球打砖块")
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 48)
        self.font_small = pygame.font.Font(None, 36)
        self.reset_game()

    def reset_game(self):
        self.paddle = Paddle()
        self.ball = Ball()
        self.bricks = []
        self.score = 0
        self.lives = 3
        self.bricks_destroyed = 0
        self.game_over = False
        self.victory = False
        self.create_bricks()

    def create_bricks(self):
        self.bricks = []
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                x = BRICK_OFFSET_LEFT + col * (BRICK_WIDTH + BRICK_PADDING)
                y = BRICK_OFFSET_TOP + row * (BRICK_HEIGHT + BRICK_PADDING)
                color = BRICK_COLORS[row % len(BRICK_COLORS)]
                self.bricks.append(Brick(x, y, color))

    def handle_input(self):
        keys = pygame.key.get_pressed()
        
        # 键盘控制
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.paddle.move(-1)
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.paddle.move(1)

        # 鼠标控制
        if pygame.mouse.get_focused():
            mouse_x, _ = pygame.mouse.get_pos()
            self.paddle.set_position(mouse_x)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_SPACE:
                    if self.game_over or self.victory:
                        self.reset_game()
                if event.key == pygame.K_r:
                    self.reset_game()

        return True

    def check_collisions(self):
        if not self.ball.active:
            return

        # 球拍碰撞
        if self.ball.rect.colliderect(self.paddle.rect) and self.ball.vy > 0:
            # 根据击中球拍的位置调整反弹角度
            hit_pos = (self.ball.x - self.paddle.rect.centerx) / (self.paddle.rect.width / 2)
            self.ball.vx = hit_pos * BALL_SPEED * 1.5
            self.ball.vy = -abs(self.ball.vy)
            self.ball.y = self.paddle.rect.top - self.ball.size // 2

        # 砖块碰撞
        for brick in self.bricks:
            if brick.active and self.ball.rect.colliderect(brick.rect):
                brick.active = False
                self.score += 10
                self.bricks_destroyed += 1
                
                # 确定碰撞方向
                overlap_left = self.ball.rect.right - brick.rect.left
                overlap_right = brick.rect.right - self.ball.rect.left
                overlap_top = self.ball.rect.bottom - brick.rect.top
                overlap_bottom = brick.rect.bottom - self.ball.rect.top

                min_overlap = min(overlap_left, overlap_right, overlap_top, overlap_bottom)

                if min_overlap == overlap_left or min_overlap == overlap_right:
                    self.ball.vx = -self.ball.vx
                else:
                    self.ball.vy = -self.ball.vy
                
                break  # 每帧只处理一个砖块碰撞

        # 检查胜利条件
        if self.bricks_destroyed >= len(self.bricks):
            self.victory = True

    def update(self):
        if self.game_over or self.victory:
            return

        self.ball.move()
        self.check_collisions()

        # 检查球是否掉落
        if self.ball.is_out():
            self.lives -= 1
            if self.lives > 0:
                self.ball.reset()
                self.paddle.x = (SCREEN_WIDTH - self.paddle.width) // 2
                self.paddle.rect.x = self.paddle.x
            else:
                self.game_over = True

    def draw_ui(self):
        # 绘制分数（右上角）
        score_text = self.font_small.render(f"Score: {self.score}", True, WHITE)
        self.screen.blit(score_text, (SCREEN_WIDTH - score_text.get_width() - 20, 10))

        # 绘制生命值（左上角，用心形符号表示）
        lives_text = self.font_small.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(lives_text, (20, 10))

    def draw_game_over(self):
        # 半透明遮罩
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))

        if self.victory:
            text = self.font_large.render("VICTORY!", True, (100, 255, 100))
            sub_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)
        else:
            text = self.font_large.render("GAME OVER", True, (255, 100, 100))
            sub_text = self.font_medium.render(f"Final Score: {self.score}", True, WHITE)

        restart_text = self.font_small.render("Press SPACE to restart", True, LIGHT_GRAY)

        self.screen.blit(text, ((SCREEN_WIDTH - text.get_width()) // 2, SCREEN_HEIGHT // 2 - 80))
        self.screen.blit(sub_text, ((SCREEN_WIDTH - sub_text.get_width()) // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(restart_text, ((SCREEN_WIDTH - restart_text.get_width()) // 2, SCREEN_HEIGHT // 2 + 80))

    def draw(self):
        # 背景
        self.screen.fill(DARK_BLUE)

        # 绘制游戏对象
        for brick in self.bricks:
            brick.draw(self.screen)
        
        self.paddle.draw(self.screen)
        self.ball.draw(self.screen)

        # UI
        self.draw_ui()

        # 游戏结束画面
        if self.game_over or self.victory:
            self.draw_game_over()

        pygame.display.flip()

    def run(self):
        running = True
        while running:
            running = self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()
