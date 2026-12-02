from pygame import Vector2

"""
Convierte las coordenadas del mundo a coordenadas de pantalla
y permite el correcto seguimiento del jugador
"""


# Cámara horizontal: sigue al jugador y mantiene un desplazamiento (offset)
# que se resta a las posiciones del mundo para obtener la posición en pantalla.
class Camera:
    def __init__(self, width: int, height: int, world_width: int | None = None) -> None:
        self.width = width
        self.height = height
        self.world_width = world_width
        self.offset = Vector2(0, 0)

    # Coloca al jugador al 35 % del ancho de pantalla y limita la cámara a los bordes del mundo.
    def follow(self, player):
        target_x = self.width * 0.35
        offset_x = player.x - target_x
        # Máximo desplazamiento posible: largo del mundo menos el ancho de la pantalla.
        max_offset = (
            max(0, self.world_width - self.width)
            if self.world_width is not None
            else float("inf")
        )
        # Recorta el offset entre 0 y max_offset para no mostrar fuera del nivel.
        self.offset.x = max(0, min(offset_x, max_offset))
        self.offset.y = 0

    # Convierte un rect del mundo en un rect de pantalla desplazándolo por la cámara.
    def update(self, rect):
        return rect.move(-self.offset.x, -self.offset.y)
