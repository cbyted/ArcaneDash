# Guarda los fotogramas de una animación y, si es direccional, su versión
# espejada (mirando a la izquierda).
class Animation:
    # frames: lista de superficies; flipped_frames: lista espejada o None si la
    # animación no es direccional.
    def __init__(self, frames=None, flipped_frames=None):
        self.frames = frames
        self.flipped_frames = flipped_frames
        # OJO: esta asignación está repetida (no cambia el resultado).
        self.frames = frames

    # Cantidad de fotogramas según la dirección en que mira el personaje.
    def get_total_frames(self, facing_left=False):
        if facing_left:
            return len(self.flipped_frames)
        return len(self.frames)

    # Devuelve el fotograma `index`; usa la versión espejada solo si existe.
    def get_frame(self, index, facing_left=False):
        if facing_left and self.flipped_frames is not None:
            return self.flipped_frames[index]
        return self.frames[index]
