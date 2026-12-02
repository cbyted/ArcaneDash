import pygame
from settings import WIDTH, HEIGHT


# Pantalla final. Se usa tanto para victoria (won=True) como para derrota.
class EndScene:
    """Pantalla final: victoria o derrota, con opción de reintentar o volver al menú."""

    # won: resultado de la partida; elapsed: segundos que duró (viene de GameScene).
    def __init__(
        self, assets_manager, ui, button_width, button_height, won, elapsed=0.0
    ):
        self.ui = ui
        self.won = won
        self.elapsed = elapsed

        self.bg = assets_manager.open_image(assets_manager.get_background("menu"))
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        self.title_font = assets_manager.get_font(72)
        self.text_font = assets_manager.get_font(36)

        # Botones con la posición vertical al final; el texto cambia según el resultado.
        self.retry_btn = ui.create_button(
            self.text_font,
            "PLAY AGAIN" if won else "RETRY",
            button_width,
            button_height,
            450,
        )
        self.menu_btn = ui.create_button(
            self.text_font,
            "MENU",
            button_width,
            button_height,
            550,
        )
        # Ambos botones devuelven acciones que Game interpreta ("play" reinicia, "menu" vuelve).
        self.buttons = [(self.retry_btn, "play"), (self.menu_btn, "menu")]

    # Clic en un botón devuelve su acción; Enter = jugar de nuevo; Esc = menú.
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button, action in self.buttons:
                if button.rect.collidepoint(event.pos):
                    return action
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "play"
            if event.key == pygame.K_ESCAPE:
                return "menu"

    # No hay lógica por frame; devuelve None para que Game no cambie de escena.
    def update(self, dt=None):
        return None

    def draw(self, screen, dt=None):
        screen.blit(self.bg, (0, 0))
        screen.blit(self.overlay, (0, 0))

        # Título y color según el resultado: dorado si ganó, rojo si perdió.
        title = "YOU WIN!" if self.won else "GAME OVER"
        color = self.ui.GOLDEN if self.won else (210, 60, 60)
        self.ui.draw_text(screen, title, self.title_font, 150, color)

        # Convierte los segundos de la partida a minutos y segundos.
        minutes, seconds = divmod(int(self.elapsed), 60)
        self.ui.draw_text(
            screen,
            f"Tiempo: {minutes:02d}:{seconds:02d}",
            self.text_font,
            300,
            self.ui.IVORY,
        )

        for button, _ in self.buttons:
            button.draw(
                screen,
                self.ui.BUTTON_BLUE,
                self.ui.BUTTON_HOVER,
                self.ui.IVORY,
                self.ui.GOLDEN,
            )
