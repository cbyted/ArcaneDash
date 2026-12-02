import pygame
from settings import WIDTH, HEIGHT


# Pantalla de pausa que se muestra al pulsar Esc en la partida.
class PauseScene:
    def __init__(self, assets_manager, ui, button_width, button_height):
        self.ui = ui
        self.assets_manager = assets_manager

        menu_bg_path = self.assets_manager.get_background(scene_name="pause")
        self.menu_bg = self.assets_manager.open_image(menu_bg_path)
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        self.title_font = self.assets_manager.get_font(72)
        self.text_font = self.assets_manager.get_font(36)

        self.button_width = button_width
        self.button_height = button_height

        # BACK devuelve la acción "menu" (sale de la partida); Enter reanuda con "resume".
        self.back_btn = self.ui.create_button(
            self.text_font,
            "BACK",
            button_width,
            button_height,
            500,
        )

        self.leave_btn = self.ui.create_button(
            self.text_font,
            "LEAVE",
            button_width,
            button_height,
            600,
        )

        self.buttons = [
            (self.back_btn, "menu"),
            (self.leave_btn, "leave"),
        ]

    # Clic en un botón devuelve su acción; Enter reanuda la partida.
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button, action in self.buttons:
                # Print de depuración (se ejecuta con cada clic); se puede quitar al terminar.
                print(action, button.rect)
                if event.button == 1 and button.rect.collidepoint(event.pos):
                    return action

        if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
            return "resume"

    # Dibuja el fondo de pausa, la capa oscura, los textos y los botones.
    def draw(self, screen, dt=None):
        screen.blit(self.menu_bg, (0, 0))
        screen.blit(self.overlay, (0, 0))

        self.ui.draw_text(
            screen,
            "Game Paused",
            self.title_font,
            150,
            self.ui.IVORY,
        )
        self.ui.draw_text(
            screen,
            "Press enter to continue...",
            self.text_font,
            350,
            self.ui.IVORY,
        )

        for button, action in self.buttons:
            button.draw(
                screen,
                self.ui.BUTTON_BLUE,
                self.ui.BUTTON_HOVER,
                self.ui.IVORY,
                self.ui.GOLDEN,
            )

    # La pausa no tiene lógica por frame.
    def update(self, dt=None):
        pass
