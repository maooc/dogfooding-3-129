import pygame
import sys
import random

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("弹球打砖块游戏")

BLUE_DARK = (20, 30, 80)
WHITE = (255, 255, 255)
COLORS = [
    (255, 100, 100),
    (100, 255, 100),
    (100, 100, 255),
    (255, 255, 100),
    (255, 150, 50),
    (200, 100, 255)
]

PADDLE_WIDTH = 100
PADDLE_HEIGHT = 15
PADDLE_SPEED = 8
BALL_RADIUS = 10
BALL_SPEED = 5
BRICK_ROWS = 6
BRICK_COLS = 10
BRICK_WIDTH = 70
BRICK_HEIGHT = 25
BRICK_PADDING = 8

font = pygame.font.Font(None, 36)
large_font = pygame.font.Font(None, 72)


class Paddle:
    def __init__(self):
        self.rect = pygame.Rect(
            WIDTH // 2 - PADDLE_WIDTH // 2,
            HEIGHT - 40,
            PADDLE_WIDTH,
            PADDLE_HEIGHT
        )

    def update(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.rect.x -= PADDLE_SPEED
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.rect.x += PADDLE_SPEED

        mouse_x, _ = pygame.mouse.get_pos()
        if pygame.mouse.get_rel() != (0, 0):
            self.rect.centerx = mouse_x

        self.rect.x = max(0, min(self.rect.x, WIDTH - PADDLE_WIDTH))

    def draw(self):
        pygame.draw.rect(screen, WHITE, self.rect)
        pygame.draw.rect(screen, (200, 200, 200), self.rect, 2)


class Ball:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.dx = BALL_SPEED * random.choice([1, -1])
        self.dy = -BALL_SPEED
        self.rect = pygame.Rect(
            self.x - BALL_RADIUS,
            self.y - BALL_RADIUS,
            BALL_RADIUS * 2,
            BALL_RADIUS * 2
        )

    def update(self):
        self.x += self.dx
        self.y += self.dy
        self.rect.center = (self.x, self.y)

        if self.x - BALL_RADIUS <= 0 or self.x + BALL_RADIUS >= WIDTH:
            self.dx *= -1
        if self.y - BALL_RADIUS <= 0:
            self.dy *= -1

    def draw(self):
        pygame.draw.circle(screen, WHITE, (int(self.x), int(self.y)), BALL_RADIUS)
        pygame.draw.circle(screen, (200, 200, 200), (int(self.x), int(self.y)), BALL_RADIUS, 2)

    def collide_paddle(self, paddle):
        if self.rect.colliderect(paddle.rect) and self.dy > 0:
            self.dy *= -1
            hit_pos = (self.x - paddle.rect.centerx) / (PADDLE_WIDTH // 2)
            self.dx = hit_pos * BALL_SPEED

    def is_out(self):
        return self.y > HEIGHT


class Brick:
    def __init__(self, row, col):
        self.row = row
        self.rect = pygame.Rect(
            col * (BRICK_WIDTH + BRICK_PADDING) + 50,
            row * (BRICK_HEIGHT + BRICK_PADDING) + 50,
            BRICK_WIDTH,
            BRICK_HEIGHT
        )
        self.color = COLORS[row % len(COLORS)]

    def draw(self):
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 1)


class Game:
    def __init__(self):
        self.paddle = Paddle()
        self.ball = Ball()
        self.bricks = []
        self.score = 0
        self.lives = 3
        self.bricks_destroyed = 0
        self.game_over = False
        self.win = False
        self.create_bricks()

    def create_bricks(self):
        self.bricks = []
        for row in range(BRICK_ROWS):
            for col in range(BRICK_COLS):
                self.bricks.append(Brick(row, col))

    def reset(self):
        self.paddle = Paddle()
        self.ball = Ball()
        self.score = 0
        self.lives = 3
        self.bricks_destroyed = 0
        self.game_over = False
        self.win = False
        self.create_bricks()

    def update(self):
        if self.game_over or self.win:
            return

        self.paddle.update()
        self.ball.update()
        self.ball.collide_paddle(self.paddle)

        if self.ball.is_out():
            self.lives -= 1
            if self.lives <= 0:
                self.game_over = True
            else:
                self.ball.reset()

        for brick in self.bricks[:]:
            if self.ball.rect.colliderect(brick.rect):
                self.ball.dy *= -1
                self.bricks.remove(brick)
                self.score += 10
                self.bricks_destroyed += 1

        if not self.bricks:
            self.win = True

    def draw(self):
        screen.fill(BLUE_DARK)

        self.paddle.draw()
        self.ball.draw()
        for brick in self.bricks:
            brick.draw()

        score_text = font.render(f"分数: {self.score}", True, WHITE)
        lives_text = font.render(f"生命: {self.lives}", True, WHITE)
        bricks_text = font.render(f"消灭砖块: {self.bricks_destroyed}/{BRICK_ROWS * BRICK_COLS}", True, WHITE)
        screen.blit(score_text, (WIDTH - 150, 20))
        screen.blit(lives_text, (20, 20))
        screen.blit(bricks_text, (WIDTH // 2 - bricks_text.get_width() // 2, 20))

        if self.game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            game_over_text = large_font.render("游戏结束", True, (255, 100, 100))
            final_score = font.render(f"最终得分: {self.score}", True, WHITE)
            final_bricks = font.render(f"消灭砖块: {self.bricks_destroyed}/{BRICK_ROWS * BRICK_COLS}", True, WHITE)
            restart_text = font.render("按空格键重新开始", True, WHITE)

            screen.blit(game_over_text, (WIDTH // 2 - game_over_text.get_width() // 2, HEIGHT // 2 - 100))
            screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(final_bricks, (WIDTH // 2 - final_bricks.get_width() // 2, HEIGHT // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 60))

        if self.win:
            overlay = pygame.Surface((WIDTH, HEIGHT))
            overlay.set_alpha(200)
            overlay.fill((0, 0, 0))
            screen.blit(overlay, (0, 0))

            win_text = large_font.render("恭喜胜利!", True, (100, 255, 100))
            final_score = font.render(f"最终得分: {self.score}", True, WHITE)
            final_bricks = font.render(f"消灭砖块: {self.bricks_destroyed}/{BRICK_ROWS * BRICK_COLS}", True, WHITE)
            restart_text = font.render("按空格键重新开始", True, WHITE)

            screen.blit(win_text, (WIDTH // 2 - win_text.get_width() // 2, HEIGHT // 2 - 100))
            screen.blit(final_score, (WIDTH // 2 - final_score.get_width() // 2, HEIGHT // 2 - 30))
            screen.blit(final_bricks, (WIDTH // 2 - final_bricks.get_width() // 2, HEIGHT // 2 + 10))
            screen.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 60))


def main():
    clock = pygame.time.Clock()
    game = Game()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and (game.game_over or game.win):
                    game.reset()
                if event.key == pygame.K_ESCAPE:
                    running = False

        game.update()
        game.draw()
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
