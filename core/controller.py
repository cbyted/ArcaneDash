import pygame
import cv2
import threading
import mediapipe as mp

"""
Interfaz de entrada del juego. Cualquier controlador (teclado, MediaPipe...)
debe ofrecer:
    handle_event(event)  -> None
    poll()               -> (action, jump)
donde action es "left", "right" o "idle" y jump es True una sola vez por salto.
"""


# Controlador de teclado: A/D o flechas para moverse, espacio para saltar.
# Sirve como alternativa a la cámara durante el desarrollo.
class KeyboardController:
    def __init__(self):
        self.jump = False

    # Marca el salto cuando se pulsa espacio (se consume en get_action).
    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
            self.jump = True

    # Devuelve (acción, salto). Acción: "left", "right" o "idle".
    def get_action(self):
        keys = pygame.key.get_pressed()
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            action = "right"
        elif keys[pygame.K_a] or keys[pygame.K_LEFT]:
            action = "left"
        else:
            action = "idle"

        # OJO: aquí se usa self._jump pero el atributo definido es self.jump; con el
        # teclado esto lanzaría AttributeError.
        jump, self.jump = self._jump, False
        return action, jump


"""
Controlador por visión: usa la mano frente a la cámara.
 
    - Mano a la izquierda de la imagen  -> "left"
    - Mano a la derecha de la imagen    -> "right"
    - Mano en el centro                 -> "idle"
    - Cerrar el puño                    -> salto
 
Tiene los mismos métodos que KeyboardController: handle_event() y poll().
La cámara se lee en un hilo aparte para no bajar los FPS del juego.
"""


# Controlador por visión: la cámara se lee en un hilo aparte (loop) y el juego
# solo consulta el último estado (self.action / self.jump) con get_action().
class VisionController:
    # Fracciones del ancho de la imagen que separan las zonas izquierda / centro / derecha.
    LEFT_ZONE = 0.40
    RIGHT_ZONE = 0.60

    # camera_idx: índice de la webcam; show_preview: muestra la ventana "Camara".
    def __init__(self, camera_idx=0, show_preview=True):
        self.camera_index = camera_idx
        self.show_preview = show_preview

        self.action = "idle"
        self.running = True
        self.jump = False
        self.fist = False

        # Hilo daemon: se cierra solo al terminar el programa.
        self.thread = threading.Thread(target=self.loop, daemon=True)
        self.thread.start()

        # OJO: el hilo ya arrancó arriba y loop() asigna self.cap y self.hands; estas dos
        # líneas podrían pisar esos valores con None (condición de carrera).
        self.cap = None
        self.hands = None

    # Bucle del hilo: lee la cámara, detecta la mano con MediaPipe y actualiza
    # self.action y self.jump. Corre mientras la cámara esté abierta.
    def loop(self):
        # Abre la webcam y configura MediaPipe Hands para seguir una sola mano.
        self.cap = cv2.VideoCapture(self.camera_index)
        mp_hands = mp.solutions.hands
        mp_draw = mp.solutions.drawing_utils
        self.hands = mp_hands.Hands(
            max_num_hands=1,
            min_detection_confidence=0.6,
            min_tracking_confidence=0.5,
        )

        while self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                break

            # Espejo horizontal: mover la mano a la derecha se ve a la derecha en pantalla.
            frame = cv2.flip(frame, 1)
            # OpenCV usa BGR y MediaPipe espera RGB.
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            results = self.hands.process(rgb_frame)

            if results.multi_hand_landmarks:
                hand = results.multi_hand_landmarks[0]
                lm = hand.landmark

                # Movimiento: posición horizontal de la palma (punto 9)
                # Posición horizontal (0 a 1) del centro de la palma; decide izquierda/derecha/quieto.
                x = lm[9].x
                if x < self.LEFT_ZONE:
                    self.action = "left"
                elif x > self.RIGHT_ZONE:
                    self.action = "right"
                # Sin mano detectada: el mago se queda quieto.
                else:
                    self.action = "idle"

                # Puño: la punta de cada dedo queda más abajo que su articulación
                # Pares (punta, articulación) de índice, medio, anular y meñique.
                dedos = [(8, 6), (12, 10), (16, 14), (20, 18)]
                # Un dedo está doblado si su punta queda más abajo (mayor y) que su articulación.
                doblados = sum(lm[punta].y > lm[art].y for punta, art in dedos)
                # Se considera puño si al menos 3 de los 4 dedos están doblados.
                is_fist = doblados >= 3

                # El salto se dispara solo al cerrar el puño (flanco), no mientras se mantiene cerrado.
                if is_fist and not self.fist:
                    self.jump = True
                self.fist = is_fist

                # Dibuja el esqueleto de la mano sobre la vista previa.
                mp_draw.draw_landmarks(frame, hand, mp_hands.HAND_CONNECTIONS)
            else:
                self.action = "idle"
                self.fist = False

            # Vista previa con las líneas que marcan las zonas izquierda y derecha.
            if self.show_preview:
                h, w = frame.shape[:2]
                cv2.line(
                    frame,
                    (int(w * self.LEFT_ZONE), 0),
                    (int(w * self.LEFT_ZONE), h),
                    (0, 255, 255),
                    1,
                )
                cv2.line(
                    frame,
                    (int(w * self.RIGHT_ZONE), 0),
                    (int(w * self.RIGHT_ZONE), h),
                    (0, 255, 255),
                    1,
                )
                cv2.imshow("Camara", frame)
                cv2.waitKey(1)

        # OJO: VisionController no tiene el atributo `controller`; probablemente
        # debería ser self.destroy().
        self.controller.destroy()

    # Libera la cámara, MediaPipe y las ventanas de OpenCV.
    def destroy(self):
        self.cap.release()
        self.hands.close()
        cv2.destroyAllWindows()

    # La visión no usa eventos de Pygame; existe para cumplir la misma interfaz.
    def handle_event(self, event):
        pass

    # Devuelve (acción, salto) y reinicia el salto para que se use una sola vez.
    def get_action(self):
        jump, self.jump = self.jump, False
        return self.action, jump

    # Pide detener el controlador (la bandera `running` aún no se consulta en loop).
    def stop(self):
        self.running = False
