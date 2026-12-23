"""أيقونات صغيرة مرسومة بالكود (للأزرار النصية) + أزرار دائرية."""
import math
import pygame
from settings import WHITE, PANEL


def home_icon(size=26):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    m = size / 2
    pygame.draw.polygon(s, WHITE, [(m, 2), (size - 2, m), (size - 5, m), (size - 5, size - 3),
                                   (5, size - 3), (5, m), (2, m)])
    pygame.draw.rect(s, (140, 50, 235), (m - 3.5, m + 2, 7, size - 3 - m - 2))
    return s


def retry_icon(size=26):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    rect = pygame.Rect(3, 3, size - 6, size - 6)
    pygame.draw.arc(s, WHITE, rect, math.radians(40), math.radians(330), 4)
    # رأس السهم
    tip = (c + 9, c - 9)
    pygame.draw.polygon(s, WHITE, [(tip[0] + 4, tip[1] - 4), (tip[0] - 7, tip[1] - 3),
                                   (tip[0] + 1, tip[1] + 8)])
    return s


def back_arrow(size=26):
    s = pygame.Surface((size, size), pygame.SRCALPHA)
    c = size // 2
    pygame.draw.line(s, WHITE, (4, c), (size - 4, c), 4)
    pygame.draw.polygon(s, WHITE, [(3, c), (c, 4), (c, size - 4)])
    return s


def round_icon(icon, diameter=56, fill=PANEL, border=(140, 60, 235)):
    """يحط أي أيقونة داخل دائرة داكنة بإطار بنفسجي (مثل أزرار القائمة الرئيسية)."""
    s = pygame.Surface((diameter + 12, diameter + 12), pygame.SRCALPHA)
    c = (s.get_width() // 2, s.get_height() // 2)
    pygame.draw.circle(s, (*border, 60), c, diameter // 2 + 5)
    pygame.draw.circle(s, fill, c, diameter // 2)
    pygame.draw.circle(s, border, c, diameter // 2, 3)
    s.blit(icon, icon.get_rect(center=c))
    return s
