from .enemy import Enemy
from settings import GROUND_Y


class Spider(Enemy):
    enemy_type = "Spider"
    sprite_width = 0
    sprite_height = 0
    animation_specs = {
        "attack": ("attack", True),
        "die": ("die", True),
        "idle": ("idle", True),
        "run": ("run", True),
    }

    SPRITE_W = 680
    SPRITE_H = 464

    # Ajustar con DEBUG_HITBOXES = True
    hitbox_scale = (0.30, 0.25)
    hitbox_bottom_pad = 0.06

    def __init__(self, asset_manager, x: int, vel: int):
        y = GROUND_Y - self.SPRITE_H + 80
        super().__init__(
            asset_manager,
            x,
            y,
            self.SPRITE_W,
            self.SPRITE_H,
            x - 300,
            x + 300,
            vel,
        )
