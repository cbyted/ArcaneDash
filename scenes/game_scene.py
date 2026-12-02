import pygame
import random

from entities.background import Background
from entities.wizard import Wizard
from entities.camera import Camera
from entities.spider import Spider
from entities.spider2 import Spider2
from entities.bat import Bat

from core.controller import KeyboardController
from ui.hud import HUD
from settings import (
    WIDTH,
    HEIGHT,
    LEVEL_LENGTH,
    FINISH_X,
)


# Escena de la partida: crea el nivel, actualiza jugador y enemigos y decide
# si se gana o se pierde. update() devuelve "win" o "lose" a Game.
class GameScene:
    # controller: VisionController (cámara) o, si no se pasa, KeyboardController.
    def __init__(self, assets_manager, controller=None):
        self.assets_manager = assets_manager
        self.controller = controller or KeyboardController()

        self.background = Background(self.assets_manager)
        # Wizard(assets, 420): 420 es la velocidad horizontal en px/s.
        self.player = Wizard(self.assets_manager, 420)
        self.camera = Camera(WIDTH, HEIGHT, LEVEL_LENGTH)

        # Generación simple al iniciar la partida (la posición cambia en cada partida).
        # Arañas: una cada 1000-1500 px, desde x=1800 hasta antes de la meta
        self.spiders = []
        x = 1800
        while x < FINISH_X - 900:
            tipo = random.choice((Spider, Spider2))
            self.spiders.append(tipo(self.assets_manager, x, 120))
            x += random.randint(1000, 1500)

        # El tercer argumento (120) es el valor de velocidad que recibe Bat.
        # Murciélagos: uno cada 800 px, a distinta altura
        self.bats = []
        for x in range(500, FINISH_X, 800):
            y = random.randint(30, 230)
            self.bats.append(Bat(self.assets_manager, x, y, 120))
        self.hud = HUD(self.assets_manager)
        # self.font y self.result no se usan en el resto de la clase (por ahora).
        self.font = self.assets_manager.get_font(64)

        self.elapsed = 0.0
        self.result = None  # "win" / "lose" cuando termina la partida

    # Reenvía el evento al controlador y devuelve "pause" con Esc.
    def handle_event(self, event):
        self.controller.handle_event(event)
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            return "pause"

    # Avance del jugador en el nivel (0 a 1); lo muestra el HUD.
    @property
    def progress(self):
        return max(0.0, min(1.0, self.player.x / FINISH_X))

    # Se llama una vez por frame. Devuelve "win", "lose" o None (la partida sigue).
    # Game procesa el valor devuelto y cambia a EndScene.
    def update(self, dt):
        # Derrota: la vida llegó a 0.
        if self.player.is_dead:
            return "lose"
        # Victoria: el jugador alcanzó la meta.
        elif self.player.hitbox.centerx >= FINISH_X:
            return "win"

        # Cronómetro de la partida (se muestra en el HUD y en la pantalla final).
        self.elapsed += dt

        # Lee el estado de la mano/teclado: acción de movimiento y si hay que saltar.
        action, jump = self.controller.get_action()
        if jump:
            self.player.jump()

        self.player.update(action, dt)
        # La cámara se reposiciona después de mover al jugador.
        self.camera.follow(self.player)

        for enemy in self.bats + self.spiders:
            enemy.update(dt, player=self.player)

    # Orden de dibujo: fondo, murciélagos, arañas, jugador y HUD encima.
    def draw(self, screen, dt):
        self.background.display_background(screen, camera=self.camera)

        for bat in self.bats:
            bat.animate(screen, dt, camera=self.camera)

        for spider in self.spiders:
            spider.animate(screen, dt, camera=self.camera)

        self.player.animate(screen, dt, camera=self.camera)
        self.hud.draw(screen, self.player, self.progress, self.elapsed, dt)
