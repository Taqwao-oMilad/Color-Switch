"""شاشة اختيار المستوى."""
import pygame
from settings import WIDTH, WHITE, CYAN, PURPLE, YELLOW, PANEL, LEVELS
from screen import Screen
from ui import Button, Hover, draw_text, blur, mark_hover
import ui

CARD_COLORS = {1: CYAN, 2: (150, 60, 235), 3: YELLOW}


class LevelSelectScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.bg = self.res.background_for("levels")
        self.ring = self.res.image("ring.png", width=62)
        self.star_img = self.res.image("star.png", width=20)
        self.play_icon = self.res.image("icon_play_btn.png", width=76)
        self.buttons = []
        self.cards = []
        for n in (1, 2, 3):
            rect = pygame.Rect(40, 150 + (n - 1) * 130, WIDTH - 80, 108)
            self.cards.append((n, rect))
            if self.is_unlocked(n):
                self.buttons.append(Button(self.play_icon, (rect.right - 46, rect.centery),
                                           lambda n=n: self.play(n)))
        self.card_hover = {n: Hover() for n in (1, 2, 3)}
        self._glows = {}
        self.back_btn = Button(self.res.image("icon_back.png", width=76), (54, 735), self.back)
        self.buttons.append(self.back_btn)

    def is_unlocked(self, n):
        if n not in LEVELS:
            return False
        return n == 1 or (n - 1) in self.game.progress["done"]

    def play(self, n):
        self.sound.play("click")
        self.game.start_level(n)

    def back(self):
        self.sound.play("click")
        self.game.show_menu()

    def handle_event(self, event):
        for b in self.buttons:
            if b.handle_event(event):
                return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for n, rect in self.cards:
                if rect.collidepoint(event.pos) and self.is_unlocked(n):
                    self.play(n)
                    return

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        draw_text(surface, "Select Level", self.res.font(32), WHITE, center=(WIDTH // 2, 80), glow=CYAN)
        pygame.draw.line(surface, CYAN, (WIDTH // 2 - 110, 112), (WIDTH // 2 - 20, 112), 3)
        pygame.draw.line(surface, YELLOW, (WIDTH // 2 + 20, 112), (WIDTH // 2 + 110, 112), 3)

        for n, rect in self.cards:
            unlocked = self.is_unlocked(n)
            color = CARD_COLORS[n] if unlocked else (90, 85, 130)
            inside = unlocked and rect.collidepoint(ui.MOUSE)
            if inside:
                mark_hover()
            h = self.card_hover[n].update(inside)
            lift = int(6 * h)
            if h > 0.01:
                glow = self._card_glow(n, rect.size, color)
                glow.set_alpha(int(255 * h))
                surface.blit(glow, glow.get_rect(center=(rect.centerx, rect.centery - lift)))
            rect = rect.move(0, -lift)
            panel = pygame.Surface(rect.size, pygame.SRCALPHA)
            pygame.draw.rect(panel, (22, 18, 56, 235), panel.get_rect(), border_radius=22)
            pygame.draw.rect(panel, color, panel.get_rect(), 3 + int(2 * h), border_radius=22)
            surface.blit(panel, rect)

            thumb = self.ring if unlocked else self._dim(self.ring)
            surface.blit(thumb, thumb.get_rect(center=(rect.left + 55, rect.centery)))
            draw_text(surface, f"Level {n}", self.res.font(22), WHITE if unlocked else (150, 145, 190),
                      topleft=(rect.left + 105, rect.top + 18))
            if n in LEVELS:
                sub = LEVELS[n]["name"] if unlocked else "Locked"
                draw_text(surface, sub, self.res.font(16), (190, 185, 230),
                          topleft=(rect.left + 105, rect.top + 50))
                total = LEVELS[n]["stars"]
                draw_text(surface, f"{total} stars to collect", self.res.font(16), YELLOW,
                          topleft=(rect.left + 105, rect.top + 74))
            else:
                draw_text(surface, "Coming soon", self.res.font(16), (190, 185, 230),
                          topleft=(rect.left + 105, rect.top + 50))
            if unlocked:
                for i in range(3):
                    img = self.star_img if i < self.game.rating(n) else self._dim(self.star_img)
                    surface.blit(img, (rect.left + 232 + i * 22, rect.top + 18))
        for b in self.buttons:
            b.draw(surface, dy=-int(6 * self.card_hover[self._card_of(b)].v) if self._card_of(b) else 0)

    def _card_of(self, btn):
        for n, rect in self.cards:
            if btn is not self.back_btn and rect.collidepoint(btn.rect.center):
                return n
        return None

    def _card_glow(self, n, size, color):
        if n not in self._glows:
            pad = 30
            s = pygame.Surface((size[0] + pad * 2, size[1] + pad * 2), pygame.SRCALPHA)
            pygame.draw.rect(s, (*color, 255), pygame.Rect(pad, pad, *size), border_radius=22)
            g = pygame.Surface(s.get_size(), pygame.SRCALPHA)
            b = blur(s, 6)
            g.blit(b, (0, 0))
            g.blit(b, (0, 0))
            self._glows[n] = g
        return self._glows[n]

    @staticmethod
    def _dim(img):
        d = img.copy()
        d.fill((90, 90, 90, 255), special_flags=pygame.BLEND_RGBA_MULT)
        return d
