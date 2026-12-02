import pygame

from settings import (
    WIDTH,
    HEIGHT,
    FPS,
    TITLE,
    BUTTON_WIDTH,
    BUTTON_HEIGHT,
)
from core.assets_manager import AssetsManager
from core.controller import VisionController
from ui.ui import UserInterface
from core.scene_manager import SceneManager
from scenes.menu_scene import MenuScene
from scenes.game_scene import GameScene
from scenes.pause_scene import PauseScene
from scenes.end_scene import EndScene


# Clase principal: crea la ventana, el controlador y las escenas, y ejecuta el bucle.
class Game:
    def __init__(self):
        # Inicializa todos los módulos de Pygame.
        pygame.init()
        pygame.mixer.init()

        self.running = True
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(TITLE)

        self.clock = pygame.time.Clock()
        self.assets_manager = AssetsManager()
        self.ui = UserInterface(WIDTH // 2)
        # Guarda la GameScene en curso mientras el juego está en pausa para poder reanudarla.
        self.game_state = None

        # Un único controlador de visión compartido por todas las partidas:
        # así la cámara no se reabre cada vez que se empieza a jugar.
        self.controller = VisionController()

        # La primera escena es el menú principal.
        self.scene_manager = SceneManager(
            MenuScene(
                self.assets_manager,
                self.ui,
                BUTTON_WIDTH,
                BUTTON_HEIGHT,
            ),
        )

        self.menu_music = self.assets_manager.get_sound("menu")
        self.game_atmosphere = self.assets_manager.get_sound("game")
        self.current_sound = self.menu_music

    # Las escenas devuelven textos ("play", "pause", "win"...) y aquí se convierten en
    # cambios de escena. Ojo: "help" (botón HELP del menú) todavía no tiene rama.
    def handle_action(self, action):
        # La mayoría de los frames no hay acción.
        if action is None:
            return

        # Crea una partida nueva (también se usa para PLAY AGAIN / RETRY).
        if action == "play":
            self.current_sound.stop()
            self.current_sound = self.game_atmosphere
            self.current_sound.play(loops=-1)
            self.scene_manager.change(GameScene(self.assets_manager, self.controller))
        elif action == "leave":
            self.running = False
        # Vuelve al menú con una escena nueva.
        elif action == "menu":
            self.current_sound.stop()
            self.current_sound = self.menu_music
            self.current_sound.play(loops=-1)
            self.scene_manager.change(
                MenuScene(
                    self.assets_manager,
                    self.ui,
                    BUTTON_WIDTH,
                    BUTTON_HEIGHT,
                ),
            )
        # Solo se puede pausar desde la partida; se guarda para reanudar.
        elif action == "pause":
            current = self.scene_manager.current()
            if isinstance(current, GameScene):
                self.game_state = current
                self.scene_manager.change(
                    PauseScene(
                        self.assets_manager, self.ui, BUTTON_WIDTH, BUTTON_HEIGHT
                    )
                )
        # Reanuda la partida guardada con todo su estado (posición, vida, enemigos).
        elif action == "resume":
            if self.game_state is not None:
                self.scene_manager.change(self.game_state)
        # Fin de partida: pasa a EndScene con el resultado y el tiempo de la partida.
        # Nota: game_state no se limpia, sigue apuntando a la partida anterior.
        elif action in ("win", "lose"):
            elapsed = getattr(self.scene_manager.current(), "elapsed", 0.0)
            if action == "win":
                self.assets_manager.get_sound("win").play()
            else:
                self.assets_manager.get_sound("lose").play()

            self.game_state = None
            self.scene_manager.change(
                EndScene(
                    self.assets_manager,
                    self.ui,
                    BUTTON_WIDTH,
                    BUTTON_HEIGHT,
                    won=(action == "win"),
                    elapsed=elapsed,
                )
            )

    # Bucle principal: eventos -> actualización -> dibujo, hasta que running sea False.
    def run(self):
        self.menu_music.play(loops=-1)
        while self.running:
            # dt en segundos; se limita a 0.05 para que un lag no haga saltos enormes.
            dt = min(self.clock.tick(FPS) / 1000.0, 0.05)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    continue
                # Cada evento puede devolver una acción (clic en un botón, tecla Enter/Esc...).
                self.handle_action(self.scene_manager.handle_event(event))

            # update() también devuelve acciones: GameScene envía "win" o "lose" por aquí.
            self.handle_action(self.scene_manager.update(dt))
            self.scene_manager.draw(self.screen, dt)
            pygame.display.flip()

        # self.controller.stop()
        # Cierra Pygame al salir del bucle.
        pygame.quit()
