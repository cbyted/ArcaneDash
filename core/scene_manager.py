class SceneManager:
    def __init__(self, scene):
        self.scene = scene

    def current(self):
        return self.scene

    def change(self, new_scene):
        self.scene = new_scene

    def draw(self, screen, dt):
        self.scene.draw(screen, dt)

    def handle_event(self, event):
        return self.scene.handle_event(event)

    def update(self, dt):
        return self.scene.update(dt)
