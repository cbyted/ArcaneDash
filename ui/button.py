import pygame
from settings import WIDTH


class Button:
    def __init__(self, font, text, width, height, y):
        self.font = font
        self.text = text
        self.y = y
        self.width = width
        self.height = height
        self.rect = pygame.Rect((0, 0, self.width, self.height))
        self.rect.center = (WIDTH // 2, self.y)

    def draw(
        self,
        screen,
        button_color,
        hover_color,
        text_color,
        shadow_color,
    ) -> None:
        is_hover = self.rect.collidepoint(pygame.mouse.get_pos())
        color = hover_color if is_hover else button_color

        button_surface = pygame.Surface(
            (self.width, self.height),
            pygame.SRCALPHA,
        )
        local_rect = pygame.Rect(0, 0, self.width, self.height)
        pygame.draw.rect(button_surface, color, local_rect, border_radius=16)
        screen.blit(button_surface, self.rect.topleft)

        text_surf = self.font.render(self.text, True, text_color)
        text_rect = text_surf.get_rect(center=self.rect.center)

        shadow = self.font.render(self.text, True, shadow_color)
        screen.blit(shadow, (text_rect.x + 2, text_rect.y + 2))
        screen.blit(text_surf, text_rect)
