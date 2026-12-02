# Arcane Dash

Juego de plataformas 2D hecho con **Pygame** que se controla con la **mano** frente a la cámara gracias a **MediaPipe**.

Un mago debe cruzar un nivel muy largo lleno de arañas y murciélagos hasta llegar a la meta. No puede atacar: solo puede moverse y saltar para esquivar los golpes.

## Características

- Control por visión por computador: mueve la mano para caminar y cierra el puño para saltar.
- Nivel largo con cámara que sigue al jugador y fondo con desplazamiento.
- Enemigos que detectan, persiguen y atacan al jugador (arañas) y murciélagos que ambientan el nivel.
- Barra de vida, tiempo de partida y progreso del nivel en el HUD.
- Menú principal, pausa y pantalla final (victoria o derrota).
- Música de menú, música de ambiente y sonidos distintos para ganar y perder.

## Requisitos

- Python 3.10 o superior
- Webcam
- Librerías: `pygame`, `mediapipe`, `opencv-python`, `pillow`

## Instalación

```bash
git clone https://github.com/TU_USUARIO/arcane-dash.git
cd arcane-dash

python -m venv venv
# Windows
venv\Scripts\activate
# Linux / macOS
source venv/bin/activate

pip install pygame mediapipe opencv-python pillow
```

> El juego usa `mediapipe.solutions`, que está disponible en las versiones 0.10.x de MediaPipe. Si tienes errores con una versión más nueva, instala una 0.10.x.

## Cómo jugar

```bash
python main.py
```

Aparecerá una ventana llamada "Camara" con tu mano detectada y dos líneas que dividen la imagen en tres zonas.

### Controles con la mano

| Acción | Gesto |
| --- | --- |
| Caminar a la izquierda | Mano en la zona izquierda de la imagen |
| Caminar a la derecha | Mano en la zona derecha de la imagen |
| Quedarse quieto | Mano en el centro o sin mano visible |
| Saltar | Cerrar el puño |

### Teclado y mouse

| Tecla | Acción |
| --- | --- |
| `Esc` | Pausar la partida |
| `Enter` | Jugar / reanudar |
| Mouse | Elegir botones en los menús |

## Objetivo

- **Ganas** si llegas a la meta al final del nivel.
- **Pierdes** si tu vida llega a 0.

Al terminar se muestra el tiempo que tardaste.

## Estructura del proyecto

```
arcane-dash/
├── main.py             # Punto de entrada
├── game.py             # Bucle principal y cambio de escenas
├── settings.py         # Constantes del juego
├── core/               # Controladores, gestor de escenas y de recursos
├── entities/           # Jugador, enemigos, cámara, fondo y animaciones
├── scenes/             # Menú, partida, pausa y pantalla final
├── ui/                 # Botones, textos y HUD
└── assets/             # Imágenes, fuentes y sonidos
```

## Tecnologías

- Python
- Pygame
- MediaPipe Hands
- OpenCV
- Pillow


