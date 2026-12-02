import pygame
from .animation import Animation
from settings import (
    GRAVITY,
    LEVEL_LENGTH,
    PLAYER_MAX_HEALTH,
    PLAYER_INVULNERABILITY,
    PLAYER_HITBOX_SCALE,
)


# Clase base del jugador: movimiento, salto, vida, hitbox y animaciones.
# Las subclases (ej. Wizard) definen player_type y animation_specs.
class Player(pygame.sprite.Sprite):
    # Se rellenan en la subclase: nombre del sprite y {acción: (carpeta, direccional)}.
    player_type = None
    animation_specs = None

    def __init__(
        self,
        asset_manager,
        x: int,
        y: int,
        width: int,
        height: int,
        vel: int,
    ) -> None:
        pygame.sprite.Sprite.__init__(self)

        self.asset_manager = asset_manager
        self.path = self.asset_manager.get_sprite_path(self.player_type)

        # max_health y health parten de PLAYER_MAX_HEALTH; el timer cuenta la invulnerabilidad.
        # Vida
        self.max_health = PLAYER_MAX_HEALTH
        self.health = self.max_health
        self.invulnerable_timer = 0.0

        self.width = width
        self.height = height

        # Movimiento
        self.x = x
        self.y = y
        # ground_y recuerda la altura del suelo para saber cuándo termina el salto.
        self.ground_y = y
        # Impulso inicial hacia arriba (negativo en y) al saltar.
        self.jump_speed = 15
        self.vel_x = vel
        self.vel_y = 0
        self.facing_left = False
        self.is_jumping = False

        self.current_image = None

        # Animación
        self.current_action = "idle"
        self.frame = 0
        self.animation_fps = 20
        self.animation_elapsed = 0.0

        self.animations = self.load_images()

    # True cuando la vida llega a 0; GameScene lo usa para devolver "lose".
    @property
    def is_dead(self) -> bool:
        return self.health <= 0

    # Resta vida y activa la invulnerabilidad temporal.
    def take_damage(self, amount: int) -> bool:
        """Devuelve True si el golpe se aplicó (no estaba en invulnerabilidad)."""
        if self.invulnerable_timer > 0 or self.is_dead:
            return False
        self.health = max(0, self.health - amount)
        self.invulnerable_timer = PLAYER_INVULNERABILITY
        return True

    # Rectángulo del sprite en coordenadas del mundo (usa el fotograma actual).
    def get_rect(self):
        image = self.current_image
        if image is None:
            image = self.animations[self.current_action].get_frame(
                self.frame, self.facing_left
            )
        return image.get_rect(topleft=(round(self.x), round(self.y)))

    # Caja de colisión más pequeña que el sprite, anclada abajo al centro.
    # Se usa para recibir daño y para detectar la meta.
    @property
    def hitbox(self) -> pygame.Rect:
        w = int(self.width * PLAYER_HITBOX_SCALE[0])
        h = int(self.height * PLAYER_HITBOX_SCALE[1])
        rect = pygame.Rect(0, 0, w, h)
        bottom = self.y + self.height
        rect.midbottom = (round(self.x + self.width / 2), round(bottom))
        return rect

    # Crea una Animation; si es direccional también genera los fotogramas espejados.
    def make_animation(self, frames: list, *, directional: bool) -> Animation:
        flipped = (
            [pygame.transform.flip(frame, True, False) for frame in frames]
            if directional
            else None
        )
        return Animation(frames, flipped)

    # Carga, ordenados por nombre, los PNG de cada acción y los escala al tamaño del jugador.
    def load_images(self) -> dict:
        animations = {}
        for action, (directory, directional) in self.animation_specs.items():
            images = sorted((self.path / directory).glob("*.png"))
            frames = [
                self.asset_manager.open_image(
                    image, width=self.width, height=self.height
                )
                for image in images
            ]
            animations[action] = self.make_animation(frames, directional=directional)
        return animations

    # Inicia el salto solo si no está ya en el aire.
    def jump(self) -> None:
        if not self.is_jumping:
            self.vel_y = -self.jump_speed
            self.is_jumping = True

    # Avanza la lógica un frame: movimiento horizontal, límites, salto y cambio de acción.
    # `action` llega del controlador ("left", "right" o "idle"); dt está en segundos.
    def update(self, action="idle", dt=0) -> None:
        previous_action = self.current_action
        # Distancia recorrida en este frame (velocidad en px/s por tiempo).
        distance = self.vel_x * dt

        self.invulnerable_timer = max(0.0, self.invulnerable_timer - dt)

        if action == "left":
            self.x -= distance
            self.current_action = "walk"
            self.facing_left = True
        elif action == "right":
            self.x += distance
            self.current_action = "walk"
            self.facing_left = False
        else:
            self.current_action = "idle"

        # Impide salir del nivel por los lados.
        # Límites del mundo
        self.x = max(0, min(self.x, LEVEL_LENGTH - self.width))

        # Salto: la gravedad aumenta vel_y cada frame; al tocar el suelo termina.
        if self.is_jumping:
            self.current_action = "jump"
            self.vel_y += GRAVITY
            self.y += self.vel_y

            if self.y >= self.ground_y:
                self.y = self.ground_y
                self.vel_y = 0
                self.is_jumping = False

        # Al cambiar de acción la animación reinicia desde el primer fotograma.
        if self.current_action != previous_action:
            self.frame = 0
            self.animation_elapsed = 0

    # Avanza la animación según el tiempo y dibuja al jugador (con la cámara si se pasa).
    def animate(self, screen, dt, camera=None) -> None:
        self.animation_elapsed += dt
        frame_duration = 1.0 / self.animation_fps
        total_frames = self.animations[self.current_action].get_total_frames(
            self.facing_left
        )

        # Puede avanzar varios fotogramas si pasó mucho tiempo; en el salto se queda en el último.
        while self.animation_elapsed >= frame_duration:
            if not (self.current_action == "jump" and self.frame == total_frames - 1):
                self.frame = (self.frame + 1) % total_frames
            self.animation_elapsed -= frame_duration

        self.current_image = self.animations[self.current_action].get_frame(
            self.frame, self.facing_left
        )

        # Mientras es invulnerable se omite el dibujo en fotogramas alternos (parpadeo).
        # Parpadeo mientras es invulnerable
        if self.invulnerable_timer > 0 and int(self.invulnerable_timer * 12) % 2 == 0:
            return

        rect = self.current_image.get_rect(topleft=(round(self.x), round(self.y)))
        if camera is not None:
            rect = camera.update(rect)

        screen.blit(self.current_image, rect.topleft)
