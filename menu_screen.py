"""الشاشة الرئيسية: كل العناصر صور PNG من assets/images."""
import math
import pygame
from settings import WIDTH, WHITE, YELLOW, PANEL, LEVELS
from screen import Screen
from ui import Button, draw_text


class MenuScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.t = 0.0
        self.popup = False
        self.bg = self.res.background_for("menu")
        self.logo = self.res.image("logo.png", width=400)

        cx = WIDTH // 2
        self.play_btn = Button(self.res.image("btn_play.png", width=228), (cx, 472), self.start,
                                glow_color=(170, 120, 255))
        small = 100
        self.buttons = [
            self.play_btn,
            Button(self.res.image("icon_settings.png", width=small), (cx - 92, 645), self.open_options),
            Button(self.res.image("icon_stats.png", width=small), (cx, 645), self.open_popup),
            Button(self.res.image("icon_star_btn.png", width=small), (cx + 92, 645), self.start),
        ]

    def start(self):
        self.sound.play("click")
        self.game.show_level_select()

    def open_options(self):
        self.sound.play("click")
        self.game.show_options()

    def open_popup(self):
        self.sound.play("click")
        self.popup = True

    def handle_event(self, event):
        if self.popup:
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.popup = False
            return
        for b in self.buttons:
            if b.handle_event(event):
                return

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        bob = math.sin(self.t * 2) * 5
        surface.blit(self.logo, self.logo.get_rect(center=(WIDTH // 2, 200 + bob)))
        for b in self.buttons:
            b.draw(surface, hoverable=not self.popup)
        if self.popup:
            self._draw_popup(surface)

    def _draw_popup(self, surface):
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 20, 190))
        surface.blit(dim, (0, 0))
        box = pygame.Rect(0, 0, 330, 300)
        box.center = (WIDTH // 2, 400)
        pygame.draw.rect(surface, PANEL, box, border_radius=24)
        pygame.draw.rect(surface, (140, 60, 235), box, 3, border_radius=24)
        draw_text(surface, "Best Scores", self.res.font(26), WHITE, center=(box.centerx, box.top + 42))
        y = box.top + 100
        for n in sorted(LEVELS):
            best = self.game.progress["best"].get(n, 0)
            draw_text(surface, f"Level {n}", self.res.font(20), WHITE, topleft=(box.left + 40, y))
            draw_text(surface, str(best), self.res.font(20), YELLOW, topright=(box.right - 40, y))
            y += 50
        draw_text(surface, "tap to close", self.res.font(16), (160, 150, 210),
                  center=(box.centerx, box.bottom - 28))
