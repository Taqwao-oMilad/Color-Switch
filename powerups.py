"""كريستالة الزمن: لما الكرة تلمسها كل العقبات تبطؤ لمدة قصيرة (ميزة المستوى الثالث)."""
import math
import pygame
from settings import CYAN, WHITE

SS = 3


def _blur(surface, factor):
    w, h = surface.get_size()
    small = pygame.transform.smoothscale(surface, (max(1, w // factor), max(1, h // factor)))
    return pygame.transform.smoothscale(small, (w, h))


class TimeCrystal:
    R = 18

    _sprite = None

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.used = False
        self.t = 0.0
        if TimeCrystal._sprite is None:
            TimeCrystal._sprite = self._build()
        self.sprite = TimeCrystal._sprite

    @staticmethod
    def _build():
        size = 80
        big = size * SS
        c = big / 2
        glow = pygame.Surface((big, big), pygame.SRCALPHA)
        pygame.draw.circle(glow, (*CYAN, 150), (c, c), 24 * SS)
        surf = pygame.Surface((big, big), pygame.SRCALPHA)
        surf.blit(_blur(glow, 10), (0, 0))
        hh, hw = 24 * SS, 15 * SS
        top, bot = (c, c - hh), (c, c + hh)
        left, right = (c - hw, c), (c + hw, c)
        pygame.draw.polygon(surf, (40, 140, 255), [top, left, (c, c)])
        pygame.draw.polygon(surf, (40, 140, 255), [left, bot, (c, c)])
        pygame.draw.polygon(surf, (120, 235, 255), [top, right, (c, c)])
        pygame.draw.polygon(surf, (70, 200, 250), [right, bot, (c, c)])
        pygame.draw.polygon(surf, WHITE, [top, left, bot, right], 3 * SS // 2)
        pygame.draw.polygon(surf, (255, 255, 255, 200),
                            [(c - 3 * SS, c - 12 * SS), (c + 3 * SS, c - 12 * SS), (c, c - 4 * SS)])
        return pygame.transform.smoothscale(surf, (size, size))

    def update(self, dt):
        self.t += dt

    def draw(self, screen, cam_y):
        if self.used:
            return
        bob = math.sin(self.t * 3) * 5
        cx, cy = self.x, self.y + bob - cam_y
        pulse = 1 + 0.06 * math.sin(self.t * 5)
        img = pygame.transform.rotozoom(self.sprite, 0, pulse)
        screen.blit(img, img.get_rect(center=(cx, cy)))
        for k in range(3):                          # شرارات تدور حول الكريستالة
            a = self.t * 2.2 + k * 2.094
            pygame.draw.circle(screen, WHITE, (int(cx + 30 * math.cos(a)), int(cy + 30 * math.sin(a) * 0.8)), 2)

    def try_collect(self, ball):
        if self.used:
            return False
        if math.hypot(ball.x - self.x, ball.y - self.y) < self.R + ball.radius:
            self.used = True
            return True
        return False
