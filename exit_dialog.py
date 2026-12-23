"""مربع تأكيد الخروج: Yes / No."""
import pygame
from settings import WIDTH, HEIGHT, WHITE, PANEL, BTN_PURPLE, BTN_PINK
from ui import TextButton, draw_text


class ExitDialog:
    def __init__(self, game):
        self.game = game
        res = game.res
        self.box = pygame.Rect(0, 0, 340, 240)
        self.box.center = (WIDTH // 2, HEIGHT // 2)
        font = res.font(22)
        y = self.box.bottom - 55
        self.yes = TextButton("Yes", font, (self.box.centerx - 78, y), (128, 52), BTN_PINK, self.confirm)
        self.no = TextButton("No", font, (self.box.centerx + 78, y), (128, 52), BTN_PURPLE, self.cancel)
        self.res = res
        self.t = 0.0

    def open(self):
        self.t = 0.0

    def confirm(self):
        self.game.sound.play("click")
        self.game.running = False

    def cancel(self):
        self.game.sound.play("click")
        self.game.dialog_open = False

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_y, pygame.K_RETURN):
                self.confirm()
            elif event.key in (pygame.K_n, pygame.K_ESCAPE):
                self.cancel()
            return
        self.yes.handle_event(event)
        self.no.handle_event(event)

    def draw(self, surface):
        self.t = min(1.0, self.t + 1 / 20)
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 20, int(200 * self.t)))
        surface.blit(dim, (0, 0))
        pygame.draw.rect(surface, PANEL, self.box, border_radius=26)
        pygame.draw.rect(surface, (140, 60, 235), self.box, 3, border_radius=26)
        draw_text(surface, "Exit game?", self.res.font(30), WHITE,
                  center=(self.box.centerx, self.box.top + 52), glow=(140, 60, 235))
        draw_text(surface, "Are you sure you want to quit?", self.res.font(16), (200, 195, 235),
                  center=(self.box.centerx, self.box.top + 104))
        self.yes.draw(surface)
        self.no.draw(surface)
