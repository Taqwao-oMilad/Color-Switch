"""كلاس الكرة.

للكرة حالتين:
- idle : تقفز قفزات صغيرة في مكانها (في البداية، وبعد ما تاخذ نجمة) وتنتظر ضغطة اللاعب.
- حرّة: تطير بالجاذبية بعد الضغط، وتسقط إذا اللاعب ما ضغط.
"""
import math
import pygame
from settings import BALL_RADIUS

IDLE_HOP_HEIGHT = 20      # ارتفاع القفزة الصغيرة في مكانها
IDLE_HOP_PERIOD = 0.55    # مدة القفزة الواحدة بالثواني


class Ball:
    def __init__(self, x, y, color, gravity, jump_speed):
        self.x = x
        self.y = y
        self.vy = 0.0
        self.radius = BALL_RADIUS
        self.color = color
        self.gravity = gravity
        self.jump_speed = jump_speed
        self.idle = True
        self.anchor_y = y         # النقطة اللي تقفز فوقها الكرة وهي idle
        self.idle_t = 0.0
        self.trail = []

    def hold_at(self, y):
        """تخلي الكرة تقف وتقفز في مكانها عند ارتفاع y (نستعملها عند النجمة)."""
        self.idle = True
        self.anchor_y = y
        self.vy = 0.0
        self.idle_t = 0.0
        self.trail.clear()

    def jump(self):
        self.idle = False
        self.vy = -self.jump_speed

    def update(self, dt):
        if self.idle:
            self.idle_t += dt
            hop = abs(math.sin(math.pi * self.idle_t / IDLE_HOP_PERIOD)) * IDLE_HOP_HEIGHT
            target = self.anchor_y - hop
            # حركة ناعمة نحو مكان القفز (بدون قفزة مفاجئة)
            self.y += (target - self.y) * min(1.0, dt * 14)
            return
        self.vy += self.gravity * dt
        self.y += self.vy * dt
        self.trail.append((self.x, self.y))
        if len(self.trail) > 7:
            self.trail.pop(0)

    def draw(self, screen, cam_y):
        for i, (tx, ty) in enumerate(self.trail[:-1]):
            r = max(2, int(self.radius * 0.5 * (i + 1) / len(self.trail)))
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (*self.color, 90), (r, r), r)
            screen.blit(s, (tx - r, ty - cam_y - r))
        sy = int(self.y - cam_y)
        glow = pygame.Surface((self.radius * 4, self.radius * 4), pygame.SRCALPHA)
        for rr, a in ((self.radius * 2, 35), (int(self.radius * 1.5), 55)):
            pygame.draw.circle(glow, (*self.color, a), (self.radius * 2, self.radius * 2), rr)
        screen.blit(glow, (self.x - self.radius * 2, sy - self.radius * 2))
        pygame.draw.circle(screen, self.color, (int(self.x), sy), self.radius)
        light = tuple(min(255, c + 90) for c in self.color)
        pygame.draw.circle(screen, light, (int(self.x - 4), sy - 4), 4)
