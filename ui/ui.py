from .button import Button


class UserInterface:
    def __init__(self, center_x):
        self.center_x = center_x

        # Paleta inspirada en el bosque, con más contraste para la interfaz
        self.NIGHT_BLUE = (23, 35, 66)  # texto oscuro o sombra
        self.BUTTON_BLUE = (51, 84, 125)  # botón normal
        self.BUTTON_HOVER = (72, 112, 153)  # botón al pasar el cursor
        self.TURQUOISE = (99, 220, 211)  # borde o indicador activo
        self.IVORY = (255, 247, 224)  # texto principal
        self.GRAYISH_LAVENDER = (193, 207, 224)
        self.GOLDEN = (255, 204, 112)  # selección o llamada a la acción
        self.CORAL = (242, 126, 132)  # reservar para alertas

    def draw_text(
        self,
        screen,
        text,
        font,
        y,
        color,
    ) -> None:
        text = font.render(text, True, color)
        screen.blit(text, text.get_rect(center=(self.center_x, y)))

    def create_button(self, font, text, width, height, y) -> Button:
        new_button = Button(
            font,
            text,
            width,
            height,
            y,
        )
        return new_button
