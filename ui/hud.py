import pygame
from settings import WIDTH

IVORY = (159, 159, 159)
GOLD = (212, 175, 55)


def health_color(ratio):
    if ratio > 0.5:
        return (80, 200, 90)
    if ratio > 0.25:
        return (230, 190, 50)
    return (210, 60, 60)


class HUD:
    BAR = pygame.Rect(30, 30, 360, 34)

    def __init__(self, assets_manager):
        self.font = assets_manager.get_font(26)
        self.trail = None  # barra blanca que "persigue" a la vida real

    def draw(self, screen, player, progress, elapsed, dt):
        self.draw_health(screen, player, dt)
        self.draw_progress(screen, progress, elapsed)

    def draw_health(self, screen, player, dt):
        if self.trail is None:
            self.trail = float(player.health)
        if self.trail > player.health:
            self.trail = max(float(player.health), self.trail - 40 * dt)
        else:
            self.trail = float(player.health)

        bg = self.BAR
        inner = bg.inflate(-8, -8)
        pygame.draw.rect(screen, (25, 25, 30), bg, border_radius=8)

        trail_w = int(inner.width * self.trail / player.max_health)
        if trail_w > 0:
            pygame.draw.rect(
                screen,
                (240, 240, 240),
                (inner.x, inner.y, trail_w, inner.height),
                border_radius=5,
            )

        ratio = player.health / player.max_health
        fill_w = int(inner.width * ratio)
        if fill_w > 0:
            pygame.draw.rect(
                screen,
                health_color(ratio),
                (inner.x, inner.y, fill_w, inner.height),
                border_radius=5,
            )

        pygame.draw.rect(screen, IVORY, bg, 3, border_radius=8)
        label = self.font.render(f"HP {player.health}/{player.max_health}", True, IVORY)
        screen.blit(label, (bg.x, bg.bottom + 6))

    def draw_progress(self, screen, progress, elapsed):
        bar = pygame.Rect(WIDTH - 430, 40, 400, 14)
        pygame.draw.rect(screen, (25, 25, 30), bar, border_radius=7)
        fill = int(bar.width * progress)
        if fill > 0:
            pygame.draw.rect(
                screen, GOLD, (bar.x, bar.y, fill, bar.height), border_radius=7
            )
        pygame.draw.rect(screen, IVORY, bar, 2, border_radius=7)
        pygame.draw.circle(screen, IVORY, (bar.x + fill, bar.centery), 10)

        label = self.font.render("Destiny", True, IVORY)
        screen.blit(label, (bar.right - label.get_width(), bar.bottom + 8))

        minutes, seconds = divmod(int(elapsed), 60)
        timer = self.font.render(f"{minutes:02d}:{seconds:02d}", True, IVORY)
        screen.blit(timer, (bar.x, bar.bottom + 8))
