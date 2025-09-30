import pygame as pg

window_width = 700
window_height = 500
windows_title = "Miku shoot"
fps = 60
imagen_fondo = "galaxy.jpg"
PLAYER_BULLET_IMG = "bullet.png"
#music_path =



pg.init()
pg.mixer.init()
window = pg.display.set_mode((window_width, window_height))
pg.display.set_caption(windows_title)
clock = pg.time.Clock()

#pg.mixer.music.load(music_path)
#pg.mixer.music.play(-1)

fondo_surface = pg.transform. scale(pg.image.load(imagen_fondo), (window_width, window_height))

class BaseSprite(pg.sprite.Sprite):
    def __init__(self, image_path, x, y, width, height, speed):
        super().__init__() 
        self.image = pg.transform.scale(pg.image.load(image_path), (width, height))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = speed

    def draw(self, window):
            window.blit(self.image, self.rect.topleft)

last_fire_time = 0
fire_cooldown_ms = 250
bullets = pg.sprite.Group()

class PlayerShip(BaseSprite):
    def update(self):
        keys = pg.key.get_pressed()
        if keys [pg.K_LEFT] and self.rect.x > 5:
            self.rect.x -= self.speed
        if keys[pg.K_RIGHT] and self.rect.x < 610:
            self.rect.x += self.speed

    def fire (self):
        global last_fire_time
        now = pg.time.get_ticks()
        if now - last_fire_time >= fire_cooldown_ms:
            bx, by = self.rect.centerx, self.rect.top
            bullet = Bullet(bx-4, by - 16, -12)
            print(bullet)
            bullets.add(bullet)
            print("balas:", len(bullets))
            last_fire_time = now

bullet_speed = -12
class Bullet(BaseSprite):
    def __init__(self, x, y, speed_px=-12):
        # Crea la bala usando el constructor de BaseSprite
        super().__init__(
            image_path="bullet.png",   # tu imagen de bala
            x=x,
            y=y,
            width=10,                  # ajusta tamaño según tu sprite
            height=30,
            speed=speed_px
        )

    def update(self):
        # Mueve la bala hacia arriba
        self.rect.y += self.speed
        # Si sale de la pantalla, la eliminamos del grupo
        if self.rect.bottom < 0:
            self.kill()

player = PlayerShip('rocket.png', x=5, y=400, width=80, height=100, speed=10)

running = True
game_running = True
while running:
    for event in pg.event.get():
        if event.type ==pg.QUIT:
            running = False
        if event.type == pg.KEYDOWN:
            if event.key == pg.K_SPACE: 
                player.fire()
            if event.key == pg.K_p:
                game_running = not game_running
    if game_running:
        player.update()
        bullets.update()
    window.blit(fondo_surface, (0,0))
    player.draw(window)
    bullets.draw(window)
    pg.display.flip()
    clock.tick(fps)