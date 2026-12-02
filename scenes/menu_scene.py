import pygame
from settings import WIDTH, HEIGHT


# Menú principal: fondo, título y botones PLAY / LEAVE.
class MenuScene:
    def __init__(self, assets_manager, ui, button_width, button_height):
        self.ui = ui
        self.assets_manager = assets_manager

        # Fondo del menú con una capa negra semitransparente para dar contraste al texto.
        menu_bg_path = self.assets_manager.get_background(scene_name="menu")
        self.menu_bg = self.assets_manager.open_image(menu_bg_path)
        self.overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        self.overlay.fill((0, 0, 0, 150))

        self.title_font = self.assets_manager.get_font(72)
        self.text_font = self.assets_manager.get_font(36)

        self.button_width = button_width
        self.button_height = button_height

        # Los botones se crean con la UI; el último número es su posición vertical.
        self.play_btn = self.ui.create_button(
            self.text_font,
            "PLAY",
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

        # Pares (botón, acción): la acción es lo que se devuelve a Game al hacer clic.
        self.menu_buttons = [
            (self.play_btn, "play"),
            (self.leave_btn, "leave"),
        ]

    # Clic izquierdo en un botón devuelve su acción; Enter = jugar; Esc = salir.
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            for button, action in self.menu_buttons:
                if event.button == 1 and button.rect.collidepoint(event.pos):
                    return action

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                return "play"
            if event.key == pygame.K_ESCAPE:
                return "leave"

    # Dibuja fondo, capa oscura, título, subtítulo y botones (con color según el mouse).
    def draw(self, screen, dt=None):
        screen.blit(self.menu_bg, (0, 0))
        screen.blit(self.overlay, (0, 0))

        self.ui.draw_text(
            screen,
            "Arcane Dash",
            self.title_font,
            100,
            self.ui.IVORY,
        )
        self.ui.draw_text(
            screen,
            "Nouvelle Party",
            self.text_font,
            300,
            self.ui.IVORY,
        )

        for button, action in self.menu_buttons:
            button.draw(
                screen,
                self.ui.BUTTON_BLUE,
                self.ui.BUTTON_HOVER,
                self.ui.IVORY,
                self.ui.GOLDEN,
            )

    # El menú no tiene lógica por frame.
    def update(self, dt=None):
        pass
