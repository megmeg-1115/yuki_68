import pygame
import sys
import random
import time

pygame.init()

# 基本設定
WIDTH, HEIGHT = 800, 480
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Snow Battle Deluxe")
clock = pygame.time.Clock()
FONT = pygame.font.SysFont(None, 28)
BIG_FONT = pygame.font.SysFont(None, 56)

# 色
SKY_TOP = (210, 235, 255)
SKY_BOTTOM = (240, 250, 255)
GROUND = (235, 240, 240)
BLACK = (0, 0, 0)
RED = (220, 50, 50)
WHITE = (255, 255, 255)
OUTLINE = (180, 180, 180)
PLAYER = (70, 100, 220)

# プレイヤー
player_x = WIDTH // 2
player_y = HEIGHT - 55
player_speed = 6

# 弾
snowballs = []
SNOWBALL_RADIUS = 12
SHOT_COOLDOWN = 0.6  # 要望通り少し短く
last_shot_time = 0.0

def random_snowman_pos(existing, min_dist=100):
    for _ in range(100):
        x = random.randint(80, WIDTH - 80)
        y = random.randint(120, 220)
        if all(((x - e.x) ** 2 + (y - e.y) ** 2) ** 0.5 > min_dist for e in existing):
            return x, y
    return random.randint(80, WIDTH - 80), random.randint(120, 220)

class Snowman:
    def __init__(self, existing=[]):
        self.spawn_random(existing)

    def spawn_random(self, existing=[]):
        self.x, self.y = random_snowman_pos(existing)
        self.max_hp = 2
        self.hp = self.max_hp
        self.alive = True
        self.respawn_timer = 0.0

    def hit(self):
        if not self.alive:
            return False
        self.hp -= 1
        if self.hp <= 0:
            self.alive = False
            self.respawn_timer = 0.6
            return True
        return False

    def update(self, dt, snowmen):
        if not self.alive:
            self.respawn_timer -= dt
            if self.respawn_timer <= 0:
                self.spawn_random(snowmen)

    def draw(self, surface):
        if not self.alive:
            return
        bottom_r, top_r = 38, 26
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), bottom_r)
        pygame.draw.circle(surface, OUTLINE, (int(self.x), int(self.y)), bottom_r, 2)
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y - 50)), top_r)
        pygame.draw.circle(surface, OUTLINE, (int(self.x), int(self.y - 50)), top_r, 2)
        hp_text = FONT.render(str(self.hp), True, BLACK)
        surface.blit(hp_text, (self.x - hp_text.get_width() // 2, self.y - 80))

    def get_rect(self):
        return pygame.Rect(self.x - 38, self.y - 75, 76, 85)

# 雪だるま初期生成
snowmen = []
for _ in range(6):
    snowmen.append(Snowman(snowmen))

# 雪エフェクト
particles = []
background_snow = []

def spawn_snow_effect(x, y):
    for _ in range(14):
        vx = random.uniform(-1.5, 1.5)
        vy = random.uniform(-2.3, -0.3)
        life = random.uniform(0.45, 0.8)
        particles.append({"x": x, "y": y, "vx": vx, "vy": vy, "life": life})

for _ in range(80):
    background_snow.append({
        "x": random.randint(0, WIDTH),
        "y": random.randint(0, HEIGHT),
        "speed": random.uniform(0.5, 1.5),
        "radius": random.randint(1, 3)
    })

def update_background_snow():
    for s in background_snow:
        s["y"] += s["speed"]
        if s["y"] > HEIGHT:
            s["y"] = -5
            s["x"] = random.randint(0, WIDTH)

def draw_background_snow(surface):
    for s in background_snow:
        pygame.draw.circle(surface, WHITE, (int(s["x"]), int(s["y"])), s["radius"])

# ゲーム管理
GAME_TIME = 30.0
time_left = GAME_TIME
score = 0
game_over = False

while True:
    dt = clock.tick(60) / 1000.0
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

    keys = pygame.key.get_pressed()

    if game_over:
        if keys[pygame.K_r]:
            time_left = GAME_TIME
            score = 0
            game_over = False
            snowballs.clear()
            particles.clear()
            snowmen = []
            for _ in range(6):
                snowmen.append(Snowman(snowmen))
            last_shot_time = 0.0
    else:
        time_left -= dt
        if time_left <= 0:
            time_left = 0
            game_over = True

        if keys[pygame.K_LEFT]:
            player_x -= player_speed
        if keys[pygame.K_RIGHT]:
            player_x += player_speed
        player_x = max(30, min(WIDTH - 30, player_x))

        now = time.time()
        if keys[pygame.K_SPACE] and (now - last_shot_time) >= SHOT_COOLDOWN:
            snowballs.append({"x": player_x, "y": player_y - 25, "vy": -11})
            last_shot_time = now

        for b in snowballs:
            b["y"] += b["vy"]
        snowballs = [b for b in snowballs if b["y"] > -30]

        for s in snowmen:
            s.update(dt, snowmen)

        for b in snowballs[:]:
            b_rect = pygame.Rect(
                b["x"] - SNOWBALL_RADIUS,
                b["y"] - SNOWBALL_RADIUS,
                SNOWBALL_RADIUS * 2,
                SNOWBALL_RADIUS * 2
            )
            hit = False
            for s in snowmen:
                if s.alive and b_rect.colliderect(s.get_rect()):
                    died = s.hit()
                    if died:
                        score += 1
                        spawn_snow_effect(s.x, s.y - 30)
                    hit = True
                    break
            if hit:
                snowballs.remove(b)

        for p in particles:
            p["x"] += p["vx"]
            p["y"] += p["vy"]
            p["life"] -= dt
        particles = [p for p in particles if p["life"] > 0]

        update_background_snow()

    # 描画
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(SKY_TOP[0] * (1 - ratio) + SKY_BOTTOM[0] * ratio)
        g = int(SKY_TOP[1] * (1 - ratio) + SKY_BOTTOM[1] * ratio)
        b = int(SKY_TOP[2] * (1 - ratio) + SKY_BOTTOM[2] * ratio)
        pygame.draw.line(screen, (r, g, b), (0, y), (WIDTH, y))

    draw_background_snow(screen)
    pygame.draw.rect(screen, GROUND, (0, HEIGHT - 50, WIDTH, 50))

    for s in snowmen:
        s.draw(screen)

    for b in snowballs:
        pygame.draw.circle(screen, WHITE, (int(b["x"]), int(b["y"])), SNOWBALL_RADIUS)
        pygame.draw.circle(screen, OUTLINE, (int(b["x"]), int(b["y"])), SNOWBALL_RADIUS, 1)

    pygame.draw.rect(screen, PLAYER, (player_x - 18, player_y - 38, 36, 38))
    pygame.draw.circle(screen, WHITE, (player_x, player_y - 50), 16)
    pygame.draw.circle(screen, OUTLINE, (player_x, player_y - 50), 16, 1)

    for p in particles:
        pygame.draw.circle(screen, WHITE, (int(p["x"]), int(p["y"])), 5)

    score_text = FONT.render(f"Score: {score}", True, BLACK)
    time_text = FONT.render(f"Time: {int(time_left)}", True, BLACK)
    screen.blit(score_text, (10, 10))
    screen.blit(time_text, (10, 38))

    if game_over:
        over_text = BIG_FONT.render("TIME UP", True, RED)
        screen.blit(over_text, (WIDTH // 2 - over_text.get_width() // 2, HEIGHT // 2 - 70))
        final_text = FONT.render(f"Final Score: {score}", True, BLACK)
        screen.blit(final_text, (WIDTH // 2 - final_text.get_width() // 2, HEIGHT // 2 - 25))
        retry_text = FONT.render("Press R to Retry", True, BLACK)
        screen.blit(retry_text, (WIDTH // 2 - retry_text.get_width() // 2, HEIGHT // 2 + 5))

    pygame.display.flip()
