import pygame
from pathlib import Path
from PIL import Image

# WIDTH y HEIGHT se usan como tamaño por defecto al escalar imágenes.
from settings import WIDTH, HEIGHT

"""
Se encarga de manejar todos los assets del juego:
    -Musica
    -Sonidos
    -Fuentes
    -Sprites
"""


# Punto único para localizar y cargar recursos: rutas, imágenes, fuentes y sprites.
class AssetsManager:
    def __init__(self) -> None:
        # Inicializa fuentes y audio. (En los archivos revisados aún no se reproduce sonido.)
        pygame.font.init()
        pygame.mixer.init()

        # Ruta de la carpeta assets
        # La carpeta assets está un nivel por encima de la carpeta de este archivo.
        self.assets = Path(__file__).resolve().parents[1] / "assets"
        self.images = self.assets / "images"
        self.fonts = self.assets / "fonts"
        self.sounds = self.assets / "sounds"

        # Rutas para las distintas images dentro de assets
        self.background_path = self.images / "background"
        self.enemies_path = self.images / "enemies"
        self.wizard_path = self.images / "player" / "Wizard" / "BlueWizard"
        self.obstacles_path = self.images / "skills_fire"
        self.slimes_path = self.images / "SlimeGreen"

        # Tipos de texto
        self.pixel_font = self.fonts / "pixel_font.ttf"

    # Devuelve la carpeta de sprites según el nombre del personaje o del fondo.
    def get_sprite_path(self, sprite_name) -> str:
        # Obtener la ruta del sprite
        if sprite_name == "background":
            return self.background_path
        elif sprite_name == "Wizard":
            return self.wizard_path
        elif sprite_name == "Slime":
            return self.enemies_path / sprite_name
        # Arañas y murciélagos comparten la carpeta Realms.
        elif sprite_name in ["Spider", "Spider2", "Bat"]:
            return self.enemies_path / "Realms/"
        # Nombre desconocido: devuelve cadena vacía (ojo: luego se usa como ruta).
        else:
            return ""

    # Carga el sonido o la musica solicitada
    def get_sound(self, type=None):
        if type == "game":
            return pygame.mixer.Sound(str(self.sounds / "game_atmoshphere.wav"))
        elif type == "win":
            return pygame.mixer.Sound(str(self.sounds / "win.wav"))
        elif type == "lose":
            return pygame.mixer.Sound(str(self.sounds / "lose.wav"))
        elif type == "menu":
            return pygame.mixer.Sound(str(self.sounds / "menu_music.mp3"))

    # Imagen de fondo para las pantallas de menú o de pausa.
    def get_background(self, scene_name="menu"):
        if scene_name == "menu":
            return self.background_path / "menu.jpg"
        elif scene_name == "pause":
            return self.background_path / "pause.jpg"

    # Fuente pixel del juego; si falla la carga usa la fuente por defecto del sistema.
    def get_font(self, size):
        try:
            return pygame.font.Font(str(self.pixel_font), size)
        # Captura cualquier error (por ejemplo, archivo de fuente ausente).
        except:
            return pygame.font.SysFont(None, size)

    # Carga un PNG/JPG con Pillow (conserva la transparencia), lo convierte a superficie
    # de Pygame y lo escala a width x height.
    def open_image(self, path, width=WIDTH, height=HEIGHT):
        pil_image = Image.open(path).convert("RGBA")
        image = pygame.image.fromstring(pil_image.tobytes(), pil_image.size, "RGBA")
        image = pygame.transform.scale(image, (width, height))
        return image

    # Carga una hoja de sprites (spritesheet) de un enemigo; Enemy la recorta en fotogramas.
    def load_enemy_frames(self, enemy_type, filename):
        path = self.get_sprite_path(enemy_type)
        full_path = path / filename
        return pygame.image.load(full_path).convert_alpha()
