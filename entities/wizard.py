from .animation import Animation
from .player import Player
from settings import (
    PLAYER_WIDTH,
    PLAYER_HEIGHT,
    PLAYER_START_X,
    PLAYER_START_Y,
)


class Wizard(Player):
    player_type = "Wizard"
    animation_specs = {
        "idle": ("2BlueWizardIdle", True),
        "jump": ("2BlueWizardJump/Normal", True),
        "walk": ("2BlueWizardWalk", True),
    }

    def __init__(
        self,
        asset_manager,
        vel: int,
    ) -> None:

        super().__init__(
            asset_manager,
            PLAYER_START_X,
            PLAYER_START_Y,
            PLAYER_WIDTH,
            PLAYER_HEIGHT,
            vel,
        )
