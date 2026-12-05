import pygame
import random
import sys

# -------------------- تنظیمات اولیه --------------------
pygame.init()

WIDTH = 900
HEIGHT = 420
GROUND_Y = 330
FPS = 60

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Obstacle Runner - بازی پرش از موانع")
clock = pygame.time.Clock()

# رنگ‌ها
WHITE = (248, 249, 246)
BLACK = (35, 40, 45)
GRAY = (115, 125, 130)
LIGHT_GRAY = (218, 223, 220)
GREEN = (65, 145, 105)
DARK_GREEN = (40, 105, 75)
ORANGE = (238, 145, 65)
BLUE = (130, 190, 220)

font = pygame.font.Font(None, 34)
big_font = pygame.font.Font(None, 68)
small_font = pygame.font.Font(None, 25)

# -------------------- رکورد بازی --------------------
RECORD_FILE = "runner_record.txt"


def load_record():
    try:
        with open(RECORD_FILE, "r", encoding="utf-8") as file:
            return int(file.read())
    except (FileNotFoundError, ValueError):
        return 0


def save_record(value):
    try:
        with open(RECORD_FILE, "w", encoding="utf-8") as file:
            file.write(str(value))
    except OSError:
        pass


high_score = load_record()

# -------------------- بازیکن --------------------
PLAYER_WIDTH = 46
PLAYER_HEIGHT = 56
PLAYER_X = 100
GRAVITY = 2200
JUMP_POWER = -790

player_y = GROUND_Y - PLAYER_HEIGHT
player_velocity = 0
on_ground = True


def reset_player():
    global player_y, player_velocity, on_ground
    player_y = GROUND_Y - PLAYER_HEIGHT
    player_velocity = 0
    on_ground = True


def jump():
    global player_velocity, on_ground
    if on_ground:
        player_velocity = JUMP_POWER
        on_ground = False


def draw_player():
    """بازیکن را با چند شکل ساده رسم می‌کند."""
    x = PLAYER_X
    y = int(player_y)

    # بدن ربات
    pygame.draw.rect(screen, ORANGE, (x + 5, y + 13, 36, 34), border_radius=7)
    pygame.draw.rect(screen, BLACK, (x + 10, y + 2, 28, 23), border_radius=6)

    # چشم‌ها
    pygame.draw.circle(screen, WHITE, (x + 18, y + 12), 3)
    pygame.draw.circle(screen, WHITE, (x + 30, y + 12), 3)

    # آنتن
    pygame.draw.line(screen, BLACK, (x + 24, y + 2), (x + 24, y - 7), 3)
    pygame.draw.circle(screen, GREEN, (x + 24, y - 9), 4)

    # پاها؛ هنگام دویدن جابه‌جا می‌شوند
    if on_ground and game_state == "playing":
        step = int(pygame.time.get_ticks() / 100) % 2
        if step == 0:
            pygame.draw.line(screen, BLACK, (x + 15, y + 45), (x + 10, y + 55), 5)
            pygame.draw.line(screen, BLACK, (x + 33, y + 45), (x + 38, y + 53), 5)
        else:
            pygame.draw.line(screen, BLACK, (x + 15, y + 45), (x + 11, y + 53), 5)
            pygame.draw.line(screen, BLACK, (x + 33, y + 45), (x + 37, y + 55), 5)
    else:
        pygame.draw.line(screen, BLACK, (x + 15, y + 45), (x + 11, y + 54), 5)
        pygame.draw.line(screen, BLACK, (x + 33, y + 45), (x + 37, y + 54), 5)


# -------------------- موانع و پس‌زمینه --------------------
obstacles = []
clouds = [
    [180, 85, 1.0],
    [480, 125, 0.75],
    [760, 70, 0.9],
]

ground_marks = [[i * 90, GROUND_Y + 18] for i in range(12)]


def create_obstacle():
    width = random.randint(25, 38)
    height = random.randint(42, 72)
    obstacles.append({
        "x": WIDTH + 10,
        "y": GROUND_Y - height,
        "w": width,
        "h": height,
    })


def draw_obstacle(obstacle):
    x = int(obstacle["x"])
    y = int(obstacle["y"])
    w = obstacle["w"]
    h = obstacle["h"]

    # مانع شبیه یک بوته/صخره سبز
    pygame.draw.rect(screen, GREEN, (x + 7, y, w - 14, h), border_radius=5)
    pygame.draw.rect(screen, GREEN, (x, y + h // 3, 12, h // 2), border_radius=4)
    pygame.draw.rect(screen, GREEN, (x + w - 12, y + h // 2, 12, h // 3), border_radius=4)
    pygame.draw.line(screen, DARK_GREEN, (x + w // 2, y + 12), (x + w // 2, y + h - 8), 3)


def draw_cloud(x, y, scale):
    color = (232, 237, 235)
    pygame.draw.circle(screen, color, (int(x), int(y)), int(17 * scale))
    pygame.draw.circle(screen, color, (int(x + 18 * scale), int(y - 8 * scale)), int(21 * scale))
    pygame.draw.circle(screen, color, (int(x + 39 * scale), int(y)), int(16 * scale))
    pygame.draw.rect(screen, color,
                     (int(x), int(y - 2 * scale), int(39 * scale), int(16 * scale)))


def draw_background(dt, speed):
    screen.fill(WHITE)

    # خورشید
    pygame.draw.circle(screen, (248, 218, 135), (760, 95), 29)

    # ابرها
    for cloud in clouds:
        cloud[0] -= speed * 0.13 * dt
        if cloud[0] < -80:
            cloud[0] = WIDTH + random.randint(30, 180)
            cloud[1] = random.randint(55, 140)
        draw_cloud(cloud[0], cloud[1], cloud[2])

    # زمین
    pygame.draw.line(screen, BLACK, (0, GROUND_Y), (WIDTH, GROUND_Y), 3)
    for mark in ground_marks:
        mark[0] -= speed * dt
        if mark[0] < -30:
            mark[0] = WIDTH + random.randint(0, 40)
        pygame.draw.line(screen, LIGHT_GRAY,
                         (int(mark[0]), mark[1]),
                         (int(mark[0] + 20), mark[1]), 3)


# -------------------- وضعیت بازی --------------------
game_state = "menu"  # menu, playing, game_over
score = 0.0
speed = 360
spawn_timer = 0
next_spawn = random.uniform(1.0, 1.45)


def start_game():
    global game_state, score, speed, spawn_timer, next_spawn, obstacles
    game_state = "playing"
    score = 0.0
    speed = 360
    spawn_timer = 0
    next_spawn = random.uniform(1.0, 1.45)
    obstacles = []
    reset_player()


def end_game():
    global game_state, high_score
    game_state = "game_over"
    if int(score) > high_score:
        high_score = int(score)
        save_record(high_score)


def draw_center_text(text, y, font_object, color=BLACK):
    image = font_object.render(text, True, color)
    screen.blit(image, image.get_rect(center=(WIDTH // 2, y)))


# -------------------- حلقه اصلی بازی --------------------
running = True
while running:
    dt = min(clock.tick(FPS) / 1000, 0.04)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key in (pygame.K_SPACE, pygame.K_UP, pygame.K_w):
                if game_state == "menu":
                    start_game()
                elif game_state == "game_over":
                    start_game()
                else:
                    jump()

            elif event.key == pygame.K_r and game_state == "game_over":
                start_game()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if game_state in ("menu", "game_over"):
                start_game()
            else:
                jump()

    # به‌روزرسانی بازی
    if game_state == "playing":
        score += 60 * dt
        speed = min(360 + score * 2.2, 680)

        # حرکت و فرود بازیکن
        player_velocity += GRAVITY * dt
        player_y += player_velocity * dt
        if player_y >= GROUND_Y - PLAYER_HEIGHT:
            player_y = GROUND_Y - PLAYER_HEIGHT
            player_velocity = 0
            on_ground = True

        # ساخت موانع
        spawn_timer += dt
        if spawn_timer >= next_spawn:
            create_obstacle()
            spawn_timer = 0
            next_spawn = random.uniform(1.0, 1.5)

        # حرکت موانع و بررسی برخورد
        player_rect = pygame.Rect(PLAYER_X + 5, int(player_y) + 3,
                                  PLAYER_WIDTH - 10, PLAYER_HEIGHT - 4)

        for obstacle in obstacles:
            obstacle["x"] -= speed * dt
            obstacle_rect = pygame.Rect(obstacle["x"], obstacle["y"],
                                        obstacle["w"], obstacle["h"])
            if player_rect.colliderect(obstacle_rect):
                end_game()
                break

        obstacles = [ob for ob in obstacles if ob["x"] + ob["w"] > -10]

    # رسم صحنه
    draw_background(dt if game_state == "playing" else 0, speed)

    for obstacle in obstacles:
        draw_obstacle(obstacle)

    if game_state != "menu":
        draw_player()

    # امتیازها
    score_text = font.render(f"SCORE: {int(score):05d}", True, BLACK)
    record_text = small_font.render(f"BEST: {high_score:05d}", True, GRAY)
    screen.blit(score_text, (WIDTH - 205, 22))
    screen.blit(record_text, (WIDTH - 205, 54))

    # صفحه شروع
    if game_state == "menu":
        draw_center_text("OBSTACLE RUNNER", 145, big_font, DARK_GREEN)
        draw_center_text("Jump over the obstacles!", 195, font)
        draw_center_text("Press SPACE or click to start", 250, font, GRAY)
        draw_center_text("SPACE / UP = JUMP       ESC = QUIT", 380, small_font, GRAY)

    # صفحه پایان بازی
    elif game_state == "game_over":
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, 125))
        screen.blit(overlay, (0, 0))
        draw_center_text("GAME OVER", 145, big_font, (190, 65, 55))
        draw_center_text(f"Your score: {int(score)}", 205, font)
        draw_center_text("Press SPACE or R to play again", 260, font, GRAY)
        draw_center_text("Click anywhere to restart", 295, small_font, GRAY)

    pygame.display.flip()

pygame.quit()
sys.exit()
