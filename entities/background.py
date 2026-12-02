import math
from settings import WIDTH

"""
Esta clase clase se encarga de manejar el fondo y la
plataforma del juego.

Para la imagen estatica el efecto de parallax no es visible, pero 
en futuras implementaciones con tiles si deberia poder observarse.
"""


# Dibuja el fondo repitiéndolo en mosaico (tiles) según el desplazamiento de la cámara.
class Background:
    # parallax_factor = 1.0 hace que el fondo se mueva igual que la cámara;
    # un valor menor lo movería más lento (efecto de profundidad).
    def __init__(self, assets_manager, parallax_factor=1.0):
        self.assets_manager = assets_manager
        self.background_path = assets_manager.get_sprite_path("background")
        self.img_path = self.background_path / "background.png"
        # La imagen se escala al tamaño de la ventana (valores por defecto de open_image).
        self.image = self.assets_manager.open_image(self.img_path)
        self.image_width = self.image.get_width()
        self.parallax_factor = parallax_factor
        self.scroll = 0

    # Dibuja las copias necesarias del fondo para cubrir la pantalla sin huecos.
    def display_background(self, screen, camera=None):
        camera_x = camera.offset.x if camera is not None else 0
        # El módulo hace que el fondo se repita sin fin al avanzar por el nivel.
        offset = (camera_x * self.parallax_factor) % self.image_width

        # Se dibuja una copia extra para tapar el borde cuando el fondo está desplazado.
        tiles = math.ceil(WIDTH / self.image_width) + 1
        for i in range(tiles):
            x = i * self.image_width - offset
            screen.blit(self.image, (round(x), 0))
