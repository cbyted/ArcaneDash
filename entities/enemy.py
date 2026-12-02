import pygame
from .animation import Animation


# Clase base de los enemigos: carga animaciones, persigue al jugador y ataca.
# Spider, Spider2 y Bat la extienden cambiando los parámetros de clase.
class Enemy(pygame.sprite.Sprite):
    # Parámetros que define cada subclase (tipo de sprite, tamaño de fotograma y animaciones).
    enemy_type = None
    sprite_width = None
    sprite_height = None
    animation_specs = None

    # hitbox_bottom_pad sube la caja desde el borde inferior del sprite.
    # Hitbox del cuerpo como fracción del sprite (ancho, alto), anclada abajo-centro
    hitbox_scale = (0.4, 0.4)
    hitbox_bottom_pad = 0.0

    # Comportamiento (en píxeles / segundos)
    # Con esto se ajusta el comportamiento sin tocar la lógica.
    detect_range = 500  # Distancia en X a la  empieza a perseguir al jugador
    attack_range = 160  # Distancia en X en la que ataca al jugador
    attack_reach = 70  # cuánto se extiende la hitbox
    attack_delay = 1.2  # pausa entre ataques
    hit_window = (0.45, 0.8)  # tramo de la animación (0-1) en que el golpe hace daño

    # Las animaciones se cargan una sola vez por tipo y se comparten
    # Clave: (tipo, ancho, alto). Evita recargar imágenes por cada enemigo creado.
    _animation_cache = {}

    # x, y: posición inicial; patrol_*: límites de patrulla; vel: velocidad en px/s.
    def __init__(
        self,
        asset_manager,
        x: int,
        y: int,
        width: int,
        height: int,
        patrol_left: int,
        patrol_right: int,
        vel: int,
    ) -> None:
        super().__init__()

        self.asset_manager = asset_manager

        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.speed = vel
        self.patrol_left = patrol_left
        self.patrol_right = patrol_right
        self.facing_left = False

        self.current_image = None

        # Características del enemigo
        # La vida del enemigo existe, pero el jugador no puede atacar (no se usa en combate).
        self.health = 50
        self.damage = 15
        self.ground_y = y

        # Animación
        self.animation_elapsed = 0.0
        self.animation_fps = 18
        self.frame = 0

        # Acción actual
        self.current_action = None
        self.action_finished = False
        self.dead = False
        self.has_hit = False
        self.attack_cooldown = 0.0

        # Si sprite_width y sprite_height son 0 se cargan imágenes sueltas; si no, una hoja de sprites.
        key = (self.enemy_type, width, height)
        if key not in Enemy._animation_cache:
            if self.sprite_width == 0 and self.sprite_height == 0:
                Enemy._animation_cache[key] = self.load_images()
            else:
                Enemy._animation_cache[key] = self.load_animations()
        self.animations = Enemy._animation_cache[key]

        self.set_action("idle")

    # Caja del cuerpo del enemigo, anclada abajo al centro.
    @property
    def hitbox(self) -> pygame.Rect:
        w = int(self.width * self.hitbox_scale[0])
        h = int(self.height * self.hitbox_scale[1])
        rect = pygame.Rect(0, 0, w, h)
        bottom = self.y + self.height * (1 - self.hitbox_bottom_pad)
        rect.midbottom = (round(self.x + self.width / 2), round(bottom))
        return rect

    # Zona donde el golpe puede alcanzar al jugador: el hitbox ampliado por attack_reach.
    def attack_hitbox(self) -> pygame.Rect:
        # return self.hitbox.inflate(self.attack_reach, 10)
        return self.hitbox.inflate(self.attack_reach, 10)

    # Dibuja las cajas de colisión (verde: cuerpo, rojo: ataque) para ajustarlas.
    def draw_debug(self, screen, camera) -> None:
        pygame.draw.rect(screen, (0, 255, 0), camera.update(self.hitbox), 2)
        if self.current_action == "attack":
            pygame.draw.rect(
                screen, (255, 0, 0), camera.update(self.attack_hitbox()), 2
            )

    def make_animation(self, frames: list, *, directional: bool) -> Animation:
        flipped = (
            [pygame.transform.flip(frame, True, False) for frame in frames]
            if directional
            else None
        )
        return Animation(frames, flipped)

    # Recorta la hoja de sprites en fotogramas (fila por fila) y los amplía x3.
    def get_frames(self, sheet, filename) -> list:
        """Toma los spritesheets y recorta cada frame"""
        frames = []
        width, height = sheet.get_size()
        for row in range(int(height // self.sprite_height)):
            for col in range(width // self.sprite_width):
                frame = sheet.subsurface(
                    (
                        col * self.sprite_width,
                        row * self.sprite_height,
                        self.sprite_width,
                        self.sprite_height,
                    )
                )
                frames.append(pygame.transform.scale_by(frame, 3))
        return frames

    # Carga una animación por acción desde una hoja de sprites.
    def load_animations(self) -> dict:
        animations = {}
        for action, (filename, directional) in self.animation_specs.items():
            spritesheet = self.asset_manager.load_enemy_frames(
                self.enemy_type,
                filename,
            )
            frames = self.get_frames(spritesheet, filename)
            animations[action] = self.make_animation(frames, directional=directional)
        return animations

    # Carga una animación por acción desde carpetas de PNG numerados (0.png, 1.png...).
    def load_images(self) -> dict:
        animations = {}
        path = self.asset_manager.get_sprite_path(self.enemy_type)
        path = path / self.enemy_type

        for action, (directory, directional) in self.animation_specs.items():
            images = sorted(
                (path / directory).glob("*.png"),
                key=lambda image: int(image.stem),
            )
            frames = [
                self.asset_manager.open_image(
                    image, width=self.width, height=self.height
                )
                for image in images
            ]
            animations[action] = self.make_animation(frames, directional=directional)
        return animations

    # Cambia de acción y reinicia la animación solo si realmente cambió.
    def set_action(self, action):
        if action != self.current_action:
            self.current_action = action
            self.frame = 0
            self.animation_elapsed = 0
            self.action_finished = False
            self.has_hit = False

    # Aplica el daño una sola vez por ataque y solo dentro de la ventana del golpe.
    def check_attack_hit(self, player) -> None:
        """Aplica daño una sola vez, dentro de la ventana del golpe."""
        if self.current_action != "attack" or self.has_hit or player is None:
            return

        total = self.animations["attack"].get_total_frames(self.facing_left)
        # Avance de la animación de ataque de 0 a 1.
        progress = self.frame / max(1, total - 1)
        if not (self.hit_window[0] <= progress <= self.hit_window[1]):
            return
        if self.attack_hitbox().colliderect(player.hitbox):
            player.take_damage(self.damage)
            self.has_hit = True

    # IA simple: espera, persigue si el jugador está en rango y ataca si está cerca.
    def update(self, dt: float, player=None) -> None:
        if self.dead:
            return

        self.attack_cooldown = max(0.0, self.attack_cooldown - dt)

        # Deja terminar la animación antes de cambiar a otra .
        # Una animación de ataque o muerte no se interrumpe hasta terminar.
        if self.current_action in ("attack", "die") and not self.action_finished:
            self.check_attack_hit(player)
            return

        if self.current_action == "attack":  # el ataque terminó
            self.attack_cooldown = self.attack_delay
            self.set_action("idle")

        if player is None:
            self.set_action("idle")
            return

        # Distancia horizontal al jugador y dirección (1 derecha, -1 izquierda).
        dx = player.hitbox.centerx - self.hitbox.centerx
        dist = abs(dx)
        direction = 1 if dx > 0 else -1

        # Ataca si está en rango y el enfriamiento terminó; si no, persigue o descansa.
        if dist <= self.attack_range and self.attack_cooldown <= 0:
            self.facing_left = direction < 0
            self.set_action("attack")
        elif dist <= self.detect_range and dist > self.attack_range * 0.8:
            self.set_action("run")
            self.x += direction * self.speed * dt
            self.facing_left = direction < 0
        else:
            self.set_action("idle")

    # Avanza la animación y dibuja al enemigo. Los ataques y la muerte se reproducen una vez.
    def animate(self, screen, dt: float, camera=None) -> None:
        action = self.current_action
        self.animation_elapsed += dt

        frame_duration = 1.0 / self.animation_fps
        total_frames = self.animations[action].get_total_frames(self.facing_left)

        # Cuando termina la animación de ataque marca action_finished; update() lo detecta.
        one_animation = action in ("attack", "die")
        while self.animation_elapsed >= frame_duration:
            if one_animation:
                if self.frame < total_frames - 1:
                    self.frame += 1
                else:
                    self.action_finished = True
                    if action == "die":
                        self.dead = True
            else:
                self.frame = (self.frame + 1) % total_frames
            self.animation_elapsed -= frame_duration

        self.current_image = self.animations[action].get_frame(
            self.frame, self.facing_left
        )

        rect = self.current_image.get_rect(topleft=(round(self.x), round(self.y)))
        if camera is not None:
            rect = camera.update(rect)

        screen.blit(self.current_image, rect.topleft)
