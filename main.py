import pygame as pg, random
import math
# ---------------- Configuración ----------------
WINDOW_WIDTH, WINDOW_HEIGHT = 700, 500
WINDOW_TITLE = "Tirador"
TARGET_FPS = 60

BACKGROUND_IMAGE_PATH = "galaxy.jpg"
PLAYER_IMAGE_PATH = "rocket.png"
MUSIC_PATH = "fire.ogg"
SFX_FIRE_PATH = "fire.ogg"  
PLAYER_BULLET_IMG = "bullet.png"
ENEMY_IMG = "ufo.png"

# --- Configuracion Jefe ---
BOSS_HP_MAX = 40
BOSS_SIZE = (120, 96)
BOSS_OSC_AMPL = 140
BOSS_OSC_SPEED = 0.003
BOSS_Y_TARGET = 60
BOSS_SPAWN_KILLS = 6
BOSS_FIRE_MS = 900
BOSS_BULLET_SPEED = 7
BOSS_PATTERN = "aimed" # "spread"

boss_group = pg.sprite.Group()
boss_bullets = pg.sprite.Group()
boss_active = False
boss_hp = 0

BOSS_FIRE_EVENT = pg.USEREVENT + 3

# ---------------- Inicialización ----------------
pg.init()
pg.mixer.init()

screen = pg.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
pg.display.set_caption(WINDOW_TITLE)
clock = pg.time.Clock()

# Música
#pg.mixer.music.load(MUSIC_PATH)
#pg.mixer.music.play(-1)
fire_sfx = pg.mixer.Sound(SFX_FIRE_PATH)

# Fondo
background_surface = pg.transform.scale(
    pg.image.load(BACKGROUND_IMAGE_PATH),
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

# ---------------- Clases ----------------
class BaseSprite(pg.sprite.Sprite):
    def __init__(self, image_path: str, x: int, y: int, width: int, height: int, speed: int):
        super().__init__()
        
        
        self.hit_flash_timer = 0
        self.image = pg.transform.scale(pg.image.load(image_path), (width, height))
        self.normal_image = self.image.copy()
        self.hit_flash_image = self.image.copy()
        self.hit_flash_image.fill((255, 255, 255), special_flags=pg.BLEND_RGB_ADD)
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = speed
        self.power_color = None
        self.power_color_timer = 0
    
    def apply_color_tint(self, color, duration=600):
        self.power_color = color
        self.power_color_timer = pg.time.get_ticks() + duration

    def draw(self, surface):
        surface.blit(self.image, self.rect.topleft)

last_fire_time = 0
fire_cooldown_ms = 250
bullets = pg.sprite.Group()
enemies = pg.sprite.Group()
class PlayerShip(BaseSprite):
    def update(self):
        keys = pg.key.get_pressed()
        if keys[pg.K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed
        if keys[pg.K_RIGHT] and self.rect.x < WINDOW_WIDTH - self.rect.width - 5:
            self.rect.x += self.speed
        now = pg.time.get_ticks()
        if self.hit_flash_timer > now:
            self.image = self.hit_flash_image
            return
        
        if self.power_color and now < self.power_color_timer:
            tinted = self.normal_image.copy()
            tinted.fill(self.power_color, special_flags=pg.BLEND_RGB_ADD)
            self.image = tinted
        else:
            self.power_color = None
            self.image = self.normal_image
    
    def fire(self):
        global last_fire_time
        now = pg.time.get_ticks()
        if now - last_fire_time >= fire_cooldown_ms:
            bx, by = self.rect.centerx, self.rect.top
            if power_double_active:
                offset = 12
                bullets.add(Bullet(bx-4-offset, by-16, -12))
                bullets.add(Bullet(bx-4+offset, by-16, -12))
            else:
                bullet = Bullet(bx-4, by - 16, -12)
                bullets.add(bullet)
            last_fire_time = now
    def take_damage(self):
        self.hit_flash_timer = pg.time.get_ticks() + 150

bullet_speed = -12
class Bullet(BaseSprite):
    def __init__(self, x, y, speed=-12): # Crea la bala usando el constructor de BaseSprite
        super().__init__( image_path="bullet.png", # tu imagen de bala 
                         x=x, y=y, width=10, # ajusta tamaño según tu sprite 
                         height=30, speed=speed ) 
    def update(self): # Mueve la bala hacia arriba 
        self.rect.y += self.speed # Si sale de la pantalla, la eliminamos del grupo 
        if self.rect.bottom < 0: 
            self.kill()

enemy_bullets = pg.sprite.Group()
class EnemyBullet(BaseSprite):
    def __init__(self, x, y, speed=7):
        img = pg.transform.scale(pg.image.load(PLAYER_BULLET_IMG), (10,30))
        img = pg.transform.rotate(img, 180)
        super().__init__(PLAYER_BULLET_IMG, x, y, 10, 30, speed)
        self.image = img

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > WINDOW_HEIGHT:
            self.kill()

class Enemy(BaseSprite):
    def __init__(self, x, y, vy=3, homing_px=0.8):
        super().__init__(ENEMY_IMG, x, y, 60, 48, vy)
        self.homing_px = homing_px #<----------

    def update(self, player_x=None):
        self.rect.y += self.speed
        if player_x is not None:
            if player_x < self.rect.centerx:
                self.rect.x -= self.homing_px
            elif player_x > self.rect.centerx:
                self.rect.x += self.homing_px
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > 700:
            self.rect.right = 700
POWERUP_IMG = None
class PowerUp(BaseSprite):
    def __init__(self, x, y, kind, fall_speed=2):
        self.kind = kind
        if POWERUP_IMG:
            super().__init__(POWERUP_IMG, x, y, 28, 28, fall_speed)
        else:
            surf = pg.Surface((28, 28))
            if kind == "double":
                color = (80, 220, 120) # verde
            elif kind == "rapid":
                color = (255, 170, 60) # naranja
            elif kind == "shield":
                color = (0, 150, 255) # azul
            else:
                color = (255, 255, 255)

            surf.fill(color)
            super().__init__(PLAYER_IMAGE_PATH, x, y, 28, 28, fall_speed)
            self.image = surf
            self.rect = self.image.get_rect(topleft=(x,y))

    def update(self):
        self.rect.y += self.speed
        if self.rect.top > WINDOW_HEIGHT:
            self.kill()

class BossBullet(BaseSprite):
    def __init__(self, x, y, vx, vy):
        super().__init__(PLAYER_BULLET_IMG, x,y, 10, 30, 0)
        if vy > 0:
            self.image = pg.transform.rotate(self.image, 180)
        self.vx = vx
        self.vy = vy
    
    def update(self):
        self.rect.x += self.vx
        self.rect.y += self.vy
        if (self.rect.bottom < 0 or self.rect.top > WINDOW_HEIGHT or self.rect.right < 0 or self.rect.left > WINDOW_WIDTH):
            self.kill()

class BossEnemy(BaseSprite):
    def __init__(self, x, y, hp_max=BOSS_HP_MAX):
        img = pg.transform.scale(pg.image.load(ENEMY_IMG), BOSS_SIZE)
        tinted = img.copy()
        tinted.fill((255, 80, 80), special_flags=pg.BLEND_RGB_MULT) # <------ Tiñe de rojo al jefe

        super().__init__(ENEMY_IMG, x, y, BOSS_SIZE[0], BOSS_SIZE[1], 0) # BOSS_SIZE = (x, y)
        self.image = tinted
        self.hp_max = hp_max
        self.hp = hp_max

        self.normal_image = self.image.copy()
        self.hit_flash_image = self.image.copy()
        self.hit_flash_image.fill((255,255,255), special_flags=pg.BLEND_RGB_ADD)
        self.hit_flash_timer = 0

        self.x0 = x
        self.spawn_time = pg.time.get_ticks()
        self.descending = True
    
    def take_damage(self, dmg=1):
        self.hp = max(0, self.hp - dmg)
        self.hit_flash_timer = pg.time.get_ticks() + 150 # 150 ms de flash
        # hit_sound.play()
    
    def update(self, player_x=None):
        t = pg.time.get_ticks() - self.spawn_time
        if self.descending: # La aparicion del boss
            self.rect.y += 3
            if self.rect.y >= BOSS_Y_TARGET:
                self.rect.y = BOSS_Y_TARGET
                self.descending = False
        else:
            offset = int(BOSS_OSC_AMPL * math.sin(BOSS_OSC_SPEED * t))
            self.rect.x = self.x0 + offset

            if self.rect.left < 0:
                self.rect.left = 0
                self.x0 = self.rect.centerx
            if self.rect.right > WINDOW_WIDTH:
                self.rect.right = WINDOW_WIDTH
                self.x0 = self.rect.centerx
            now = pg.time.get_ticks()
            if self.hit_flash_timer > now:
                self.image = self.hit_flash_image
            else:
                self.image = self.normal_image


def spawn_boss():
    global boss_active, boss_hp
    boss_group.empty()
    boss_bullets.empty()
    # Opcional: Limpiar enemigos normales
    enemies.empty()
    bx = (WINDOW_WIDTH - BOSS_SIZE[0]) // 2
    by = -BOSS_SIZE[1]
    boss = BossEnemy(bx, by, BOSS_HP_MAX)
    boss_group.add(boss)
    boss_hp = BOSS_HP_MAX
    boss_active = True
    # Iniciamos los disparos del jefe
    pg.time.set_timer(BOSS_FIRE_EVENT, BOSS_FIRE_MS)

def draw_boss_hp(surface):
    if not boss_active or boss_group.sprites() == []:
        return
    boss = boss_group.sprites()[0]
    w, h = 320, 14
    x, y = (WINDOW_WIDTH - w) // 2, 8
    pg.draw.rect(surface, (60,20,20), (x,y, w, h), border_radius =4)
    ratio = boss.hp / boss.hp_max if boss.hp_max > 0 else 0
    pg.draw.rect(surface, (230, 60, 60), (x, y, int(w*ratio), h), border_radius=4)
    label = font.render("BOSS", True, (255,200,200))
    surface.blit(label, (x-60, y-2))

def spawn_enemy():
    x = random.randint(0, 650)
    y = random.randint(-150, -60)
    vy = random.randint(1, 3)
    hom = random.choice([0.4, 0.8, 1.2])
    e = Enemy(x, y, vy, hom)
    enemies.add(e)

def respawn_enemy(enemy):
    enemy.rect.x = random.randint(0, WINDOW_WIDTH - enemy.rect.width)
    enemy.rect.y = random.randint(-150, 60)
    enemy.speed = random.randint(2,5)

def spawn_powerup():
    if random.random() < 0.5:
        kind = ['double', 'rapid', 'shield']
        weights = [0.4, 0.4, 0.2] # la suma tien que dar 1 -> 100 %
        r = random.random()
        if r < weights[0]:
            kind = "double"
        elif r < weights[0]+weights[1]:
            kind = "rapid"
        else:
            kind = "shield"
        x = random.randint(10, WINDOW_WIDTH - 38)
        y = random.randint(-120, -40)
        powerups.add(PowerUp(x, y, kind, fall_speed=2))

font = pg.font.SysFont(None, 28)
font_big = pg.font.SysFont(None, 64)
def draw_hud(window, aciertos, esquivados, lives, score, shield_hits):
    txt = font.render(f"Aciertos: {aciertos} Esquivados: {esquivados} Vidas: {lives}  Puntos: {score} Escudo:{shield_hits}", True, (255, 255, 255))
    window.blit(txt, (10, 10))

def reset_game():
    global power_double_active, power_rapid_active
    global power_double_expires_at, power_rapid_expires_at
    global fire_cooldown_ms, difficulty_step
    global boss_active, boss_hp
    global score
    global shield_hits

    bullets.empty()
    enemies.empty()
    enemy_bullets.empty()
    powerups.empty()
    boss_group.empty()
    boss_bullets.empty()
    pg.time.set_timer(BOSS_FIRE_EVENT, 0)
    for _ in range(3):
        spawn_enemy()
    player_ship.rect.x, player_ship.rect.y = 5, 400
    player_ship.image.set_alpha(255)
    boss_active = False
    boss_hp = 0
    power_double_active = False
    power_rapid_active = False
    power_double_expires_at = 0
    power_rapid_expires_at = 0
    fire_cooldown_ms = BASE_FIRE_COOLDOWN_MS
    difficulty_step = 0
    score = 0
    shield_hits = 0
    return 0, 0, False, 3, 0 # aciertos, esquivados, game_over, lives

def apply_powerup(kind):
    global power_double_active, power_double_expires_at
    global power_rapid_active, power_rapid_expires_at, fire_cooldown_ms
    global shield_hits

    now = pg.time.get_ticks()

    if kind == "double":
        power_double_active = True
        power_double_expires_at = now + 8000 # en 8 seg
        player_ship.apply_color_tint((0,255,0), duration=1000)

    elif kind == "rapid":
        power_rapid_active = True
        power_rapid_expires_at = now + 6000 # en 6 seg
        fire_cooldown_ms = max(80, BASE_FIRE_COOLDOWN_MS // 3)
        player_ship.apply_color_tint((255, 165, 0), duration=1000)
    elif kind == "shield":
        shield_hits = 2 # aqui configuramos el numero de golpes que va a aguantar el escudo
        player_ship.apply_color_tint((0, 150, 255), duration = 1000)

def update_powerups_timers():
    global power_double_active, power_double_expires_at
    global power_rapid_active, power_rapid_expires_at, fire_cooldown_ms

    now = pg.time.get_ticks()
    if power_double_active and now > power_double_expires_at:
        power_double_active = False
    
    if power_rapid_active and now > power_rapid_expires_at:
        power_rapid_active = False
        fire_cooldown_ms = BASE_FIRE_COOLDOWN_MS

aciertos = 0
esquivados = 0
lives = 3
score = 0
shield_hits = 0 

# ---------------- Objetos ----------------
player_ship = PlayerShip(PLAYER_IMAGE_PATH, x=5, y=WINDOW_HEIGHT-100, width=80, height=100, speed=10)
for _ in range(3):
    spawn_enemy()
# ---------------- Bucle principal ----------------
running = True
state = "menu" # "menu, playing, game_over"
game_running = False
game_over = False
ENEMY_FIRE_EVENT = pg.USEREVENT + 1
pg.time.set_timer(ENEMY_FIRE_EVENT, 800) # 0.8
POWERUP_SPAWN_EVENT = pg.USEREVENT + 2
pg.time.set_timer(POWERUP_SPAWN_EVENT, 2000) # cada 6 segundos
powerups = pg.sprite.Group()
power_double_active = False
power_double_expires_at = 0

power_rapid_active = False
power_rapid_expires_at = 0
BASE_FIRE_COOLDOWN_MS = fire_cooldown_ms # guardando el valor original
difficulty_step = 0
while running:
    for event in pg.event.get():
        if event.type == pg.QUIT:
            running = False
        if event.type == pg.KEYDOWN:
            # ---- Menu inicial ----
            if state == "menu":
                if event.key == pg.K_RETURN:
                    aciertos, esquivados, game_over, lives, score = reset_game()
                    state = "playing"
                    game_running = True
            # ---- Jugando ----
            elif state == "playing":
                if event.key == pg.K_SPACE and game_running and not game_over:
                    player_ship.fire()
                if event.key == pg.K_p:
                    game_running = not game_running
            # ---- Game over ----
            if state == "game_over":
                if event.key == pg.K_r:
                    aciertos, esquivados, game_over, lives, score = reset_game()
                    state = "playing"
                    game_running = True
                if event.key == pg.K_RETURN:
                    state = "menu"
        if event.type == ENEMY_FIRE_EVENT and game_running and not game_over and len(enemies) > 0:
            shooter = random.choice(enemies.sprites())
            bx, by = shooter.rect.centerx, shooter.rect.bottom
            ebullet = EnemyBullet(bx-4, by, 7)
            enemy_bullets.add(ebullet)
        if event.type == POWERUP_SPAWN_EVENT and game_running and not game_over:
            spawn_powerup()
        if event.type == BOSS_FIRE_EVENT and  game_running and not game_over and boss_active:
            boss = boss_group.sprites()[0] if boss_group else None
            if boss is not None and not boss.descending:
                cx, cy = boss.rect.centerx, boss.rect.bottom

                hp_ratio = boss.hp / boss.hp_max if boss.hp_max > 0 else 0

                if hp_ratio > 0.25:
                    px, py = player_ship.rect.centerx, player_ship.rect.centery
                    dx, dy = px-cx, py-cy
                    length = max(1, (dx*dx +dy*dy)**0.5)
                    vx = BOSS_BULLET_SPEED * dx / length
                    vy = BOSS_BULLET_SPEED * dy / length
                    boss_bullets.add(BossBullet(cx,cy,vx,vy))

                else:
                    base_angle = math.pi / 2
                    spread = math.radians(35)
                    for i in range(-2, 3):
                        ang = base_angle + (i * spread / 2)
                        vx = BOSS_BULLET_SPEED * math.cos(ang)
                        vy = BOSS_BULLET_SPEED * math.sin(ang)
                        boss_bullets.add(BossBullet(cx, cy, vx, vy))
    # if game_running and not game_over:
    if state == "playing" and game_running and not game_over:
        player_ship.update()
        bullets.update()
        enemy_bullets.update()
        powerups.update()
        for e in enemies:
            e.update(player_ship.rect.centerx)
        
        for e in enemies:
            if e.rect.top > WINDOW_HEIGHT:
                esquivados += 1
                respawn_enemy(e)

        hits = pg.sprite.groupcollide(enemies, bullets, False, True)
        if hits:
            for e in hits.keys():
                aciertos += 1
                score += 10
                respawn_enemy(e)
        
        bullet_hits = pg.sprite.spritecollide(player_ship, enemy_bullets,True)
        if bullet_hits:
            player_ship.take_damage()
            if shield_hits > 0:
                shield_hits -= 1
            else:
                lives -= 1
                if lives <= 0:
                    game_over = True
                    state = "game_over"
                    game_running = False
                    player_ship.image.set_alpha(0)
                else: 
                    player_ship.rect.x, player_ship.rect.y = 5, WINDOW_HEIGHT - 100
                    for e in enemies:
                        respawn_enemy(e)
                    enemy_bullets.empty()

        hits_player = pg.sprite.spritecollide(player_ship, enemies, False)
        if hits_player:
            player_ship.take_damage()
            if shield_hits > 0:
                shield_hits -= 1
            else:
                lives -= 1
                if lives <= 0:
                    game_over = True
                    state = "game_over"
                    game_running=False
                    player_ship.image.set_alpha(0)
                else:
                    player_ship.rect.x, player_ship.rect.y = 5, WINDOW_HEIGHT-100
                    for e in enemies:
                        respawn_enemy(e)
        
        collected = pg.sprite.spritecollide(player_ship, powerups, True)
        for p in collected:
            apply_powerup(p.kind)
        
        update_powerups_timers()

        if boss_active:
            boss_group.update(player_ship.rect.centerx)
            boss_bullets.update() 

            if boss_group:
                boss = boss_group.sprites()[0]
                impacts = pg.sprite.groupcollide(boss_group, bullets, False, True)
                if impacts:
                    hits_count = sum(len(v) for v in impacts.values())
                    boss.take_damage(hits_count)
                    boss_hp = boss.hp

                    if boss.hp <= 0:
                        score += 150
                        boss_group.empty()
                        boss_bullets.empty()
                        pg.time.set_timer(BOSS_FIRE_EVENT, 0)
                        # boss_active = False
                        for _ in range(3):
                            spawn_enemy()

            if pg.sprite.spritecollide(player_ship, boss_bullets,  True):
                player_ship.take_damage()
                if shield_hits > 0:
                    shield_hits -= 1
                else:
                    lives -= 1
                    if lives <= 0:
                        game_over = True
                        state = "game_over"
                        game_running=False
                        player_ship.image.set_alpha(0)
                        pg.time.set_timer(BOSS_FIRE_EVENT, 0)
                    else:
                        player_ship.rect.x, player_ship.rect.y = 5,  WINDOW_HEIGHT - 100 

    if aciertos > 0:
        if aciertos // 5 > difficulty_step: # Estamos usando la operacion division entera
            difficulty_step = aciertos // 5
            for e in enemies:
                e.speed = min(e.speed + 1, 5)
    
    if not boss_active and aciertos >= BOSS_SPAWN_KILLS:
        spawn_boss()

    screen.blit(background_surface, (0, 0))
    if state == "menu":
        # --- pantalla de inicio --- 
        title = font_big.render ("Space Shooter", True, (255,255,255))
        instr1 = font.render("Enter: comenzar | <- -> mover | Espacio: Disparar", True, (255, 255,255))
        instr2 = font.render("P: pausa | R: reiniciar (en game over)", True, (200,200,200))
        tx = (WINDOW_WIDTH - title.get_width()) // 2
        ty = WINDOW_HEIGHT // 3
        screen.blit(title, (tx, ty))
        screen.blit(instr1, (40, ty+80))
        screen.blit(instr2, (40, ty+110))
    else:
        # --- Juego normal ---
        enemies.draw(screen)
        player_ship.draw(screen)
        bullets.draw(screen)
        enemy_bullets.draw(screen)
        powerups.draw(screen)
        boss_bullets.draw(screen)
        boss_group.draw(screen)
        draw_boss_hp(screen)
        draw_hud(screen, aciertos, esquivados, lives, score, shield_hits)

        if state == "game_over":
            over = font_big.render("GAME OVER", True, (255, 80, 80))
            ox = (WINDOW_WIDTH - over.get_width())//2
            oy = WINDOW_HEIGHT // 2 - 40
            screen.blit(over, (ox, oy))

            msg = font.render("R: reiniciar | Enter: Volver al menú", True, (255, 255,255))
            mx = (WINDOW_WIDTH - msg.get_width()) // 2 
            screen.blit(msg, (mx, oy + 60))

    pg.display.flip()
    clock.tick(TARGET_FPS)

pg.quit()
