import pygame
import sys
import random
import math

# =====================================================
# INITIALIZE
# =====================================================

pygame.init()

# =====================================================
# SCREEN
# =====================================================

SCREEN_WIDTH = 1100
SCREEN_HEIGHT = 700

screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))

pygame.display.set_caption("Fauna")

clock = pygame.time.Clock()

# =====================================================
# TILE SETTINGS
# =====================================================

TILE_SIZE = 40

VIEW_WIDTH = SCREEN_WIDTH // TILE_SIZE
VIEW_HEIGHT = (SCREEN_HEIGHT - 80) // TILE_SIZE

# =====================================================
# FONTS
# =====================================================

font = pygame.font.SysFont("arial", 22, bold=True)

big_font = pygame.font.SysFont("arial", 60, bold=True)

# =====================================================
# COLORS
# =====================================================

WHITE = (255, 255, 255)

BLACK = (0, 0, 0)

FOG = (10, 10, 20)

HUD_BG = (20, 20, 30)

# =====================================================
# PLAYER DATA
# =====================================================

score = 0

leaderboard = []

player_name = ""

player_x = 0
player_y = 0

health = 100

wood = 0

ammo = 30

game_over = False

# =====================================================
# WORLD
# =====================================================

world_map = {}

discovered_tiles = set()

campfires = []

enemies = []

bullets = []

particles = []

# =====================================================
# DAY NIGHT
# =====================================================

day_time = 0

DAY_LENGTH = 800
NIGHT_LENGTH = 400

is_night = False

# =====================================================
# ENEMY SYSTEM
# =====================================================

enemy_spawn_timer = 0

enemy_move_timer = 0

ENEMY_MOVE_DELAY = 22

# =====================================================
# COMBAT
# =====================================================

screen_shake = 0

attack_flash = 0

gun_cooldown = 0

# =====================================================
# PLAYER SPRITE
# =====================================================

player_surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)

pygame.draw.circle(player_surface, (255, 220, 180), (20, 10), 7)

pygame.draw.rect(player_surface, (50, 140, 255), (12, 18, 16, 14))

pygame.draw.line(player_surface, BLACK, (16, 32), (12, 39), 3)
pygame.draw.line(player_surface, BLACK, (24, 32), (28, 39), 3)

pygame.draw.rect(player_surface, (60, 60, 60), (26, 20, 10, 4))

# =====================================================
# ZOMBIE SPRITE
# =====================================================

zombie_surface = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)

pygame.draw.circle(zombie_surface, (120, 170, 120), (20, 12), 8)

pygame.draw.circle(zombie_surface, (255, 0, 0), (16, 11), 2)
pygame.draw.circle(zombie_surface, (255, 0, 0), (24, 11), 2)

pygame.draw.rect(zombie_surface, (70, 120, 70), (12, 18, 16, 14))

pygame.draw.line(zombie_surface, (90, 150, 90), (12, 22), (4, 28), 4)
pygame.draw.line(zombie_surface, (90, 150, 90), (28, 22), (36, 28), 4)

pygame.draw.line(zombie_surface, (60, 80, 60), (16, 32), (12, 39), 4)
pygame.draw.line(zombie_surface, (60, 80, 60), (24, 32), (28, 39), 4)

# =====================================================
# FUNCTIONS
# =====================================================

def get_tile(x, y):

    if (x, y) not in world_map:

        random.seed(f"{x}_{y}")

        r = random.random()

        if r < 0.12:
            world_map[(x, y)] = 1

        elif r < 0.14:
            world_map[(x, y)] = 2

        else:
            world_map[(x, y)] = 0

    return world_map[(x, y)]

# =====================================================
# REVEAL FOG
# =====================================================

def reveal(px, py):

    radius = 3 if is_night else 5

    for dy in range(-radius, radius + 1):

        for dx in range(-radius, radius + 1):

            if dx * dx + dy * dy <= radius * radius:

                discovered_tiles.add((px + dx, py + dy))

reveal(player_x, player_y)

# =====================================================
# MAIN LOOP
# =====================================================
# =====================================================
# PLAYER NAME INPUT
# =====================================================

def get_player_name():

    global player_name

    input_box = pygame.Rect(
        SCREEN_WIDTH // 2 - 220,
        SCREEN_HEIGHT // 2,
        440,
        70
    )

    while True:

        clock.tick(60)

        screen.fill((15, 18, 30))

        # =================================================
        # TITLE
        # =================================================

        title = big_font.render(
            "FAUNA",
            True,
            (255, 220, 120)
        )

        screen.blit(
            title,
            (
                SCREEN_WIDTH // 2 - title.get_width() // 2,
                140
            )
        )

        # =================================================
        # ENTER NAME
        # =================================================

        txt = font.render(
            "Enter Your Name",
            True,
            WHITE
        )

        screen.blit(
            txt,
            (
                SCREEN_WIDTH // 2 - txt.get_width() // 2,
                SCREEN_HEIGHT // 2 - 60
            )
        )

        # =================================================
        # INPUT BOX
        # =================================================

        pygame.draw.rect(
            screen,
            (40, 40, 60),
            input_box,
            border_radius=12
        )

        pygame.draw.rect(
            screen,
            (255, 220, 120),
            input_box,
            3,
            border_radius=12
        )

        name_surface = big_font.render(
            player_name,
            True,
            WHITE
        )

        screen.blit(
            name_surface,
            (
                input_box.x + 20,
                input_box.y + 5
            )
        )

        start_text = font.render(
            "Press ENTER to Continue",
            True,
            (180, 180, 180)
        )

        screen.blit(
            start_text,
            (
                SCREEN_WIDTH // 2 - start_text.get_width() // 2,
                SCREEN_HEIGHT // 2 + 100
            )
        )

        # =================================================
        # EVENTS
        # =================================================

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:

                if event.key == pygame.K_RETURN:

                    if len(player_name.strip()) > 0:

                        return

                elif event.key == pygame.K_BACKSPACE:

                    player_name = player_name[:-1]

                else:

                    if len(player_name) < 12:

                        player_name += event.unicode

        pygame.display.flip()
# =====================================================
# START MENU
# =====================================================

def start_menu():

    play_button = pygame.Rect(
        SCREEN_WIDTH // 2 - 140,
        SCREEN_HEIGHT // 2 + 40,
        280,
        90
    )

    while True:

        clock.tick(60)

        mouse_x, mouse_y = pygame.mouse.get_pos()

        # =================================================
        # BACKGROUND
        # =================================================

        screen.fill((15, 18, 30))

        # Animated stars
        for i in range(80):

            random.seed(i)

            sx = random.randint(0, SCREEN_WIDTH)
            sy = random.randint(0, SCREEN_HEIGHT)

            pygame.draw.circle(
                screen,
                (255, 255, 255),
                (sx, sy),
                1
            )

        # =================================================
        # TITLE
        # =================================================

        title = big_font.render(
            "FAUNA",
            True,
            (255, 220, 120)
        )

        screen.blit(
            title,
            (
                SCREEN_WIDTH // 2 - title.get_width() // 2,
                180
            )
        )

        # =================================================
        # SUBTITLE
        # =================================================

        subtitle = font.render(
            "Survive the night.",
            True,
            (180, 180, 180)
        )

        screen.blit(
            subtitle,
            (
                SCREEN_WIDTH // 2 - subtitle.get_width() // 2,
                270
            )
        )

        # =================================================
        # PLAY BUTTON
        # =================================================

        hovered = play_button.collidepoint(mouse_x, mouse_y)

        button_color = (
            (255, 140, 40)
            if hovered
            else
            (220, 110, 30)
        )

        pygame.draw.rect(
            screen,
            button_color,
            play_button,
            border_radius=20
        )

        pygame.draw.rect(
            screen,
            (255, 220, 120),
            play_button,
            4,
            border_radius=20
        )

        play_text = font.render(
            "PLAY",
            True,
            WHITE
        )

        screen.blit(
            play_text,
            (
                play_button.centerx - play_text.get_width() // 2,
                play_button.centery - play_text.get_height() // 2
            )
        )

        # =================================================
        # CONTROLS
        # =================================================

        controls = font.render(
            "WASD Move   |   Left Click Shoot   |   F Campfire",
            True,
            (160, 160, 160)
        )

        screen.blit(
            controls,
            (
                SCREEN_WIDTH // 2 - controls.get_width() // 2,
                SCREEN_HEIGHT - 80
            )
        )

        # =================================================
        # EVENTS
        # =================================================

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                pygame.quit()
                sys.exit()

            if event.type == pygame.MOUSEBUTTONDOWN:

                if event.button == 1:

                    if play_button.collidepoint(mouse_x, mouse_y):

                        return

        pygame.display.flip()

# =====================================================
# RUN MENU
# =====================================================
get_player_name()
start_menu()
running = True

while running:

    clock.tick(60)

    # =================================================
    # SHAKE
    # =================================================

    shake_x = 0
    shake_y = 0

    if screen_shake > 0:

        shake_x = random.randint(-4, 4)
        shake_y = random.randint(-4, 4)

        screen_shake -= 1

    # =================================================
    # COOLDOWNS
    # =================================================

    if gun_cooldown > 0:
        gun_cooldown -= 1

    if attack_flash > 0:
        attack_flash -= 1

    # =================================================
    # DAY NIGHT
    # =================================================

    if not game_over:

        day_time += 1

        if not is_night and day_time >= DAY_LENGTH:

            day_time = 0
            is_night = True

        elif is_night and day_time >= NIGHT_LENGTH:

            day_time = 0
            is_night = False

    # =================================================
    # ENEMY SPAWN
    # =================================================

    if is_night and not game_over:

        enemy_spawn_timer += 1

        if enemy_spawn_timer >= 90:

            enemy_spawn_timer = 0

            spawn_x = player_x + random.randint(-9, 9)
            spawn_y = player_y + random.randint(-9, 9)

            enemies.append([spawn_x, spawn_y])

    # =================================================
    # EVENTS
    # =================================================

    for event in pygame.event.get():

        if event.type == pygame.QUIT:

            running = False

        # =================================================
        # SHOOTING
        # =================================================

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:

            if event.button == 1:

                if ammo > 0 and gun_cooldown == 0:

                    ammo -= 1

                    gun_cooldown = 12

                    attack_flash = 4

                    screen_shake = 3

                    mx, my = pygame.mouse.get_pos()

                    player_screen_x = SCREEN_WIDTH // 2
                    player_screen_y = (VIEW_HEIGHT // 2) * TILE_SIZE

                    dx = mx - player_screen_x
                    dy = my - player_screen_y

                    dist = math.sqrt(dx * dx + dy * dy)

                    if dist != 0:

                        dx /= dist
                        dy /= dist

                    bullets.append([
                        player_x + 0.5,
                        player_y + 0.5,
                        dx,
                        dy
                    ])

        # =================================================
        # KEYBOARD
        # =================================================

        if event.type == pygame.KEYDOWN and not game_over:

            # CAMPFIRE
            if event.key == pygame.K_f:

                if wood >= 5:

                    if (player_x, player_y) not in campfires:

                        campfires.append((player_x, player_y))

                        wood -= 5

            # RELOAD
            if event.key == pygame.K_r:

                ammo += 20

            # MOVEMENT
            nx, ny = player_x, player_y

            moved = False

            if event.key in (pygame.K_w, pygame.K_UP):

                ny -= 1
                moved = True

            if event.key in (pygame.K_s, pygame.K_DOWN):

                ny += 1
                moved = True

            if event.key in (pygame.K_a, pygame.K_LEFT):

                nx -= 1
                moved = True

            if event.key in (pygame.K_d, pygame.K_RIGHT):

                nx += 1
                moved = True

            if moved:

                tile = get_tile(nx, ny)

                # TREE
                if tile == 1:

                    wood += 1
                    score +=5

                    world_map[(nx, ny)] = 0

                # FOOD
                elif tile == 2:

                    health = min(100, health + 25)

                    score +=10

                    world_map[(nx, ny)] = 0

                player_x, player_y = nx, ny

                reveal(player_x, player_y)

                # =====================================================
                # HARDER SURVIVAL DRAIN
                # =====================================================

                if is_night:

                    # Dangerous nights
                    health -= 5

                else:

                    # Day exploration still costs energy
                    health -= 3

                # CAMPFIRE HEAL
                for fx, fy in campfires:

                    dist = abs(player_x - fx) + abs(player_y - fy)

                    if dist <= 3:

                        health = min(100, health + 1)

                if health <= 0:

                    game_over = True

    # =====================================================
    # BULLETS
    # =====================================================

    new_bullets = []

    for bullet in bullets:

        bx, by, dx, dy = bullet

        bx += dx * 0.4
        by += dy * 0.4

        hit = False

        remaining_enemies = []

        for enemy in enemies:

            ex, ey = enemy

            dist = math.sqrt((bx - ex) ** 2 + (by - ey) ** 2)

            if dist < 0.7:

                hit = True
                score += 20

                screen_shake = 7

                for i in range(18):

                    particles.append([
                        ex * TILE_SIZE,
                        ey * TILE_SIZE,
                        random.randint(-7, 7),
                        random.randint(-7, 7),
                        random.randint(20, 45)
                    ])

            else:

                remaining_enemies.append(enemy)

        enemies = remaining_enemies

        if not hit:

            new_bullets.append([bx, by, dx, dy])

    bullets = new_bullets

    # =====================================================
    # ENEMY MOVEMENT
    # =====================================================

    if is_night and not game_over:

        enemy_move_timer += 1

        if enemy_move_timer >= ENEMY_MOVE_DELAY:

            enemy_move_timer = 0

            for enemy in enemies:

                ex, ey = enemy

                scared = False

                # CAMPFIRE PROTECTION
                for fx, fy in campfires:

                    dist = abs(ex - fx) + abs(ey - fy)

                    if dist <= 5:

                        scared = True

                        if ex < fx:
                            enemy[0] -= 1

                        elif ex > fx:
                            enemy[0] += 1

                        if ey < fy:
                            enemy[1] -= 1

                        elif ey > fy:
                            enemy[1] += 1

                        break

                # CHASE PLAYER
                if not scared:

                    if ex < player_x:
                        enemy[0] += 1

                    elif ex > player_x:
                        enemy[0] -= 1

                    if ey < player_y:
                        enemy[1] += 1

                    elif ey > player_y:
                        enemy[1] -= 1

    # =====================================================
    # DAMAGE
    # =====================================================

    if not game_over:

        for ex, ey in enemies:

            if ex == player_x and ey == player_y:

                health -= 12

                screen_shake = 5

                if health <= 0:

                    game_over = True

    # =====================================================
    # BACKGROUND
    # =====================================================

    if is_night:

        screen.fill((20, 20, 40))

    else:

        screen.fill((90, 210, 255))

    # =====================================================
    # CAMERA
    # =====================================================

    start_x = player_x - VIEW_WIDTH // 2
    start_y = player_y - VIEW_HEIGHT // 2

    # =====================================================
    # WORLD
    # =====================================================

    for sy in range(VIEW_HEIGHT):

        for sx in range(VIEW_WIDTH):

            gx = start_x + sx
            gy = start_y + sy

            screen_x = sx * TILE_SIZE + shake_x
            screen_y = sy * TILE_SIZE + shake_y

            rect = pygame.Rect(
                screen_x,
                screen_y,
                TILE_SIZE,
                TILE_SIZE
            )

            # UNDISCOVERED
            if (gx, gy) not in discovered_tiles:

                pygame.draw.rect(screen, FOG, rect)

            else:

                tile = get_tile(gx, gy)

                # =================================================
                # GRASS VARIATIONS
                # =================================================

                random.seed(f"grass_{gx}_{gy}")

                grass_variant = random.randint(0, 3)

                if grass_variant == 0:
                    grass_color = (50, 170, 80)

                elif grass_variant == 1:
                    grass_color = (45, 160, 75)

                elif grass_variant == 2:
                    grass_color = (55, 180, 85)

                else:
                    grass_color = (40, 150, 70)

                pygame.draw.rect(screen, grass_color, rect)

                # =================================================
                # SMALL DETAILS
                # =================================================

                detail = random.random()

                # Flowers
                if detail < 0.03:

                    pygame.draw.circle(
                        screen,
                        (255, 255, 120),
                        (
                            screen_x + random.randint(8, 32),
                            screen_y + random.randint(8, 32)
                        ),
                        2
                    )

                # Rocks
                elif detail < 0.06:

                    pygame.draw.circle(
                        screen,
                        (100, 100, 100),
                        (
                            screen_x + random.randint(8, 32),
                            screen_y + random.randint(8, 32)
                        ),
                        3
                    )

                # =================================================
                # TREES
                # =================================================

                if tile == 1:

                    pygame.draw.circle(
                        screen,
                        (20, 50, 20),
                        (
                            screen_x + 22,
                            screen_y + 24
                        ),
                        13
                    )

                    pygame.draw.circle(
                        screen,
                        (20, 100, 40),
                        (
                            screen_x + 20,
                            screen_y + 18
                        ),
                        13
                    )

                    pygame.draw.rect(
                        screen,
                        (90, 60, 30),
                        (
                            screen_x + 16,
                            screen_y + 20,
                            8,
                            12
                        )
                    )

                # =================================================
                # FOOD
                # =================================================

                elif tile == 2:

                    pygame.draw.circle(
                        screen,
                        (220, 50, 50),
                        (
                            screen_x + 20,
                            screen_y + 20
                        ),
                        10
                    )

                    pygame.draw.circle(
                        screen,
                        (255, 120, 120),
                        (
                            screen_x + 17,
                            screen_y + 17
                        ),
                        3
                    )

        # =====================================================
    # CAMPFIRES
    # =====================================================

    fire_anim = pygame.time.get_ticks() // 120

    for fx, fy in campfires:

        px = (fx - start_x) * TILE_SIZE + shake_x
        py = (fy - start_y) * TILE_SIZE + shake_y

        cx = px + 20
        cy = py + 20

        flicker = random.randint(-2, 2)

        # =================================================
        # GROUND ASH
        # =================================================

        pygame.draw.ellipse(
            screen,
            (35, 35, 35),
            (cx - 16, cy + 8, 32, 12)
        )

        # =================================================
        # LOGS
        # =================================================

        pygame.draw.line(
            screen,
            (120, 75, 40),
            (cx - 10, cy + 6),
            (cx + 10, cy - 2),
            6
        )

        pygame.draw.line(
            screen,
            (90, 55, 30),
            (cx - 10, cy - 2),
            (cx + 10, cy + 6),
            6
        )

        # =================================================
        # OUTER FIRE GLOW
        # =================================================

        pygame.draw.circle(
            screen,
            (255, 140, 40),
            (cx, cy),
            22
        )

        # =================================================
        # BIG FLAME
        # =================================================

        pygame.draw.polygon(
            screen,
            (255, 120, 0),
            [
                (cx, cy - 18 + flicker),
                (cx - 10, cy + 6),
                (cx + 10, cy + 6)
            ]
        )

        # =================================================
        # MID FLAME
        # =================================================

        pygame.draw.polygon(
            screen,
            (255, 180, 40),
            [
                (cx, cy - 12 + flicker),
                (cx - 7, cy + 4),
                (cx + 7, cy + 4)
            ]
        )

        # =================================================
        # INNER FLAME
        # =================================================

        pygame.draw.polygon(
            screen,
            (255, 230, 120),
            [
                (cx, cy - 6 + flicker),
                (cx - 4, cy + 1),
                (cx + 4, cy + 1)
            ]
        )

        # =================================================
        # SPARK PARTICLES
        # =================================================

        if fire_anim % 2 == 0:

            for i in range(2):

                spark_x = cx + random.randint(-6, 6)
                spark_y = cy - random.randint(12, 22)

                pygame.draw.circle(
                    screen,
                    (255, 220, 120),
                    (spark_x, spark_y),
                    2
                )
    # =====================================================
    # BULLETS
    # =====================================================

    for bullet in bullets:

        bx, by, dx, dy = bullet

        sx = (bx - start_x) * TILE_SIZE + shake_x
        sy = (by - start_y) * TILE_SIZE + shake_y

        pygame.draw.circle(
            screen,
            (255, 255, 0),
            (int(sx), int(sy)),
            4
        )

    # =====================================================
    # ENEMIES
    # =====================================================

    for ex, ey in enemies:

        px = (ex - start_x) * TILE_SIZE + shake_x
        py = (ey - start_y) * TILE_SIZE + shake_y

        screen.blit(zombie_surface, (px, py))

    # =====================================================
    # PLAYER
    # =====================================================

    player_screen_x = (VIEW_WIDTH // 2) * TILE_SIZE + shake_x
    player_screen_y = (VIEW_HEIGHT // 2) * TILE_SIZE + shake_y

    screen.blit(
        player_surface,
        (player_screen_x, player_screen_y)
    )

    # =====================================================
    # GUN FLASH
    # =====================================================

    if attack_flash > 0:

        pygame.draw.circle(
            screen,
            (255, 220, 100),
            (player_screen_x + 35, player_screen_y + 22),
            10
        )

    # =====================================================
    # BLOOD PARTICLES
    # =====================================================

    new_particles = []

    for particle in particles:

        px, py, vx, vy, life = particle

        px += vx
        py += vy

        vy += 0.25

        life -= 1

        sx = px - (start_x * TILE_SIZE) + shake_x
        sy = py - (start_y * TILE_SIZE) + shake_y

        pygame.draw.circle(
            screen,
            (180, 0, 0),
            (int(sx), int(sy)),
            3
        )

        if life > 0:

            new_particles.append([px, py, vx, vy, life])

    particles = new_particles

    # =====================================================
    # NIGHT DIM EFFECT
    # =====================================================

    if is_night:

        night_overlay = pygame.Surface(
            (SCREEN_WIDTH, SCREEN_HEIGHT)
        )

        night_overlay.set_alpha(110)

        night_overlay.fill((20, 20, 45))

        screen.blit(night_overlay, (0, 0))

    # =====================================================
    # HUD
    # =====================================================

    pygame.draw.rect(
        screen,
        HUD_BG,
        (0, SCREEN_HEIGHT - 80, SCREEN_WIDTH, 80)
    )

    # Health bar
    pygame.draw.rect(
        screen,
        (60, 60, 60),
        (20, SCREEN_HEIGHT - 55, 250, 28)
    )

    pygame.draw.rect(
        screen,
        (40, 220, 80),
        (20, SCREEN_HEIGHT - 55, max(0, health) * 2.5, 28)
    )

    hp_text = font.render(
        f"HP: {int(health)}",
        True,
        WHITE
    )

    screen.blit(hp_text, (105, SCREEN_HEIGHT - 53))

    cycle = "🌙 NIGHT" if is_night else "🌞 DAY"

    hud = (
        f"{cycle}    "
        f"🪵 Wood: {wood}    "
        f"🔫 Ammo: {ammo}    "
        f"🧟 Zombies: {len(enemies)}"
    )

    text = font.render(hud, True, WHITE)

    screen.blit(text, (320, SCREEN_HEIGHT - 50))

    controls = font.render(
        "WASD Move | Left Click Shoot | F Campfire | R Ammo",
        True,
        (200, 200, 200)
    )

    screen.blit(controls, (20, 15))

    score_text = font.render(
        f"⭐ Score: {score}",
        True,
        WHITE
    )

    screen.blit(score_text, (20, 45))
    # =====================================================
    # GAME OVER
    # =====================================================

    if game_over:

        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))

        overlay.set_alpha(190)

        overlay.fill(BLACK)

        screen.blit(overlay, (0, 0))

        # =================================================
        # SAVE SCORE
        # =================================================

        entry_exists = False

        for entry in leaderboard:

            if entry[0] == player_name and entry[1] == score:

                entry_exists = True

        if not entry_exists:

            leaderboard.append((player_name, score))

            leaderboard.sort(
                key=lambda x: x[1],
                reverse=True
            )

            leaderboard = leaderboard[:5]

        # =================================================
        # GAME OVER TITLE
        # =================================================

        txt = big_font.render(
            "GAME OVER",
            True,
            (255, 60, 60)
        )

        screen.blit(
            txt,
            (
                SCREEN_WIDTH // 2 - txt.get_width() // 2,
                SCREEN_HEIGHT // 2 - 170
            )
        )

        # =================================================
        # FINAL SCORE
        # =================================================

        final_score = font.render(
            f"{player_name}'s Score: {score}",
            True,
            WHITE
        )

        screen.blit(
            final_score,
            (
                SCREEN_WIDTH // 2 - final_score.get_width() // 2,
                SCREEN_HEIGHT // 2 - 90
            )
        )

        # =================================================
        # LEADERBOARD TITLE
        # =================================================

        lb_title = font.render(
            "🏆 LEADERBOARD",
            True,
            (255, 220, 120)
        )

        screen.blit(
            lb_title,
            (
                SCREEN_WIDTH // 2 - lb_title.get_width() // 2,
                SCREEN_HEIGHT // 2 - 20
            )
        )

        # =================================================
        # LEADERBOARD ENTRIES
        # =================================================

        for i, entry in enumerate(leaderboard):

            pname, pscore = entry

            line = font.render(
                f"{i + 1}. {pname}  -  {pscore}",
                True,
                WHITE
            )

            screen.blit(
                line,
                (
                    SCREEN_WIDTH // 2 - line.get_width() // 2,
                    SCREEN_HEIGHT // 2 + 30 + i * 40
                )
            )

        # =================================================
        # RESTART TEXT
        # =================================================

        restart = font.render(
            "Close window to exit",
            True,
            (180, 180, 180)
        )

        screen.blit(
            restart,
            (
                SCREEN_WIDTH // 2 - restart.get_width() // 2,
                SCREEN_HEIGHT - 100
            )
        )

    # =====================================================
    # DISPLAY
    # =====================================================

    pygame.display.flip()

# =====================================================
# QUIT
# =====================================================

pygame.quit()

sys.exit()