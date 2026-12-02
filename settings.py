# CONSTANTES PARA LA VENTANA PRINCIPAL
TITLE = "Arcane Dash"
WIDTH = 1408
HEIGHT = 752
FPS = 60

# CONSTANTES PARA EL MAPA
PARALLAX_VEL = 8
PARALLAX_SCROLL = 8

# CONSTANTES DEL NIVEL (en píxeles del mundo)
LEVEL_LENGTH = 20000  # largo total del mundo
FINISH_X = LEVEL_LENGTH - 500  # al llegar aquí se gana
GROUND_Y = HEIGHT - 40  # línea del suelo (donde se apoyan los pies)

# CONSTANTES PARA EL JUGADOR
PLAYER_WIDTH = WIDTH // 5
PLAYER_HEIGHT = HEIGHT // 3
PLAYER_SPEED = 2
PLAYER_START_X = 40
PLAYER_START_Y = HEIGHT - PLAYER_HEIGHT - 40
PLAYER_MAX_HEALTH = 100
PLAYER_INVULNERABILITY = 1.0  # segundos sin recibir daño tras un golpe

# Hitbox como fracción del sprite (ancho, alto), anclada abajo-centro
PLAYER_HITBOX_SCALE = (0.30, 0.75)

# CONSTANTES FÍSICAS
ACCELERATION = 10
GRAVITY = 0.5

# DEPURACIÓN: dibuja hitboxes para ajustarlas. Ponlo en False al terminar.
DEBUG_HITBOXES = False

# CONSTANTES PARA LA UI
BUTTON_WIDTH = 380
BUTTON_HEIGHT = 80
