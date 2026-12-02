import math
import random

from .enemy import Enemy


class Bat(Enemy):
    """Murciélago decorativo: vuela de lado a lado con un vaivén vertical."""

    enemy_type = "Bat"
    sprite_width = 0
    sprite_height = 0
    animation_specs = {
        "attack": ("attack", True),
        "die": ("die", True),
        "idle": ("idle", True),
        "run": ("run", True),
    }

    def __init__(
        self, asset_manager, x: int, y: int, vel: int, patrol_radius: int = 250
    ):
        super().__init__(
            asset_manager,
            x,
            y,
            300,
            180,
            x - patrol_radius,
            x + patrol_radius,
            vel,
        )
        self.base_y = y
        self.direction = random.choice((-1, 1))
        self.phase = random.uniform(0, math.tau)
        self.bob_amplitude = random.randint(15, 35)
        self.time = 0.0
        self.set_action("run")

    def update(self, dt: float, player=None) -> None:
        self.time += dt
        self.x += self.direction * self.speed * dt

        if self.x <= self.patrol_left:
            self.x = self.patrol_left
            self.direction = 1
        elif self.x >= self.patrol_right:
            self.x = self.patrol_right
            self.direction = -1

        self.facing_left = self.direction < 0
        self.y = (
            self.base_y + math.sin(self.time * 2.5 + self.phase) * self.bob_amplitude
        )
