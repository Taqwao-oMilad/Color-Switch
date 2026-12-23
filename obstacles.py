"""العقبات (مرسومة بالكود بجودة عالية): الحلقة الدوارة، القضبان المتحركة، ومغيّر اللون.

كل عقبة تتبني مرة وحدة كصورة (sprite) بحجم أكبر ثم تتصغر، فتطلع الحواف ناعمة بدون تسنن."""
import math
import random
import pygame
from settings import WIDTH, GAME_COLORS, MAGENTA, CYAN, YELLOW, PURPLE, WHITE

SS = 3   # معامل التكبير وقت الرسم (supersampling)


def mix_white(color, amount):
    return tuple(int(c + (255 - c) * amount) for c in color)


def blur(surface, factor=6):
    """تمويه سريع: تصغير ثم تكبير."""
    w, h = surface.get_size()
    small = pygame.transform.smoothscale(surface, (max(1, w // factor), max(1, h // factor)))
    return pygame.transform.smoothscale(small, (w, h))


def arc_pill(surf, cx, cy, r_mid, thick, a0, a1, color):
    """قوس سميك بأطراف مدورة بين الزاويتين a0 و a1 (بالدرجات، عكس عقارب الساعة)."""
    cap = thick / 2
    d = math.degrees(cap / r_mid)
    s0, s1 = a0 + d, a1 - d
    r_in, r_out = r_mid - cap, r_mid + cap
    steps = 24
    outer = [(cx + r_out * math.cos(math.radians(s0 + (s1 - s0) * i / steps)),
              cy - r_out * math.sin(math.radians(s0 + (s1 - s0) * i / steps))) for i in range(steps + 1)]
    inner = [(cx + r_in * math.cos(math.radians(s0 + (s1 - s0) * i / steps)),
              cy - r_in * math.sin(math.radians(s0 + (s1 - s0) * i / steps))) for i in range(steps, -1, -1)]
    pygame.draw.polygon(surf, color, outer + inner)
    for a in (s0, s1):
        px = cx + r_mid * math.cos(math.radians(a))
        py = cy - r_mid * math.sin(math.radians(a))
        pygame.draw.circle(surf, color, (px, py), cap)


class Obstacle:
    """الكلاس الأب لكل العقبات."""

    def __init__(self, x, y):
        self.x = x
        self.y = y

    def update(self, dt):
        pass

    def draw(self, screen, cam_y):
        pass

    def collides(self, ball):
        """ترجع True إذا العقبة تقتل الكرة."""
        return False


class RotatingRing(Obstacle):
    SEGMENT_COLORS = [MAGENTA, CYAN, YELLOW, PURPLE]   # أعلى يمين، أعلى يسار، أسفل يسار، أسفل يمين
    SAFE_EDGE = 11                                     # زاوية آمنة عند حدود كل جزء (الأطراف المدورة)
    GAP = 3                                            # فراغ بين الأجزاء (درجات)
    _cache = {}

    def __init__(self, x, y, radius=128, thickness=24, speed=60, direction=1):
        super().__init__(x, y)
        self.radius = radius          # نصف القطر الخارجي
        self.thickness = thickness
        self.speed = speed * direction
        self.angle = random.uniform(0, 360)
        key = (radius, thickness)
        if key not in RotatingRing._cache:
            RotatingRing._cache[key] = self._build_sprite()
        self.sprite = RotatingRing._cache[key]

    def _build_sprite(self):
        margin = 26
        size = (self.radius + margin) * 2
        big = size * SS
        c = big / 2
        r_mid = (self.radius - self.thickness / 2) * SS
        th = self.thickness * SS
        # طبقة التوهج
        glow = pygame.Surface((big, big), pygame.SRCALPHA)
        for k, color in enumerate(self.SEGMENT_COLORS):
            arc_pill(glow, c, c, r_mid, th + 16 * SS, k * 90 + self.GAP / 2, (k + 1) * 90 - self.GAP / 2,
                     (*color, 120))
        glow = blur(glow, 10)
        body = pygame.Surface((big, big), pygame.SRCALPHA)
        body.blit(glow, (0, 0))
        for k, color in enumerate(self.SEGMENT_COLORS):
            a0, a1 = k * 90 + self.GAP / 2, (k + 1) * 90 - self.GAP / 2
            arc_pill(body, c, c, r_mid, th, a0, a1, color)
            # لمعة خفيفة على الحافة الخارجية
            arc_pill(body, c, c, r_mid + th * 0.2, th * 0.3, a0 + 4, a1 - 4, mix_white(color, 0.45))
        return pygame.transform.smoothscale(body, (size, size))

    def update(self, dt):
        self.angle = (self.angle + self.speed * dt) % 360

    def draw(self, screen, cam_y):
        rotated = pygame.transform.rotozoom(self.sprite, self.angle, 1.0)
        screen.blit(rotated, rotated.get_rect(center=(self.x, self.y - cam_y)))

    def collides(self, ball):
        dx = ball.x - self.x
        dy = ball.y - self.y
        dist = math.hypot(dx, dy)
        r_out = self.radius
        r_in = self.radius - self.thickness
        tol = ball.radius * 0.3          # تسامح: لازم الكرة تدخل فعليًا في الحلقة
        if dist + tol < r_in or dist - tol > r_out:
            return False
        ball_angle = math.degrees(math.atan2(-dy, dx))
        local = (ball_angle - self.angle) % 360
        edge = local % 90
        if edge < self.SAFE_EDGE or edge > 90 - self.SAFE_EDGE:
            return False                 # الفراغ بين الأجزاء آمن (نفس اللي تشوفه بعينك)
        return self.SEGMENT_COLORS[int(local // 90)] != ball.color


class MovingBar(Obstacle):
    """صف من القضبان الملوّنة تتحرك أفقيًا وتعود من الجهة الثانية."""
    BAR_H = 24
    _sprites = {}

    def __init__(self, y, speed=110, direction=1, bar_w=120, colors=None):
        super().__init__(WIDTH / 2, y)
        self.bar_w = bar_w
        self.bar_h = self.BAR_H
        self.colors = colors or [CYAN, MAGENTA, YELLOW, PURPLE]
        n = len(self.colors)
        self.spacing = bar_w + 36
        self.loop = n * self.spacing
        self.speed = speed * direction
        self.t = random.uniform(0, self.loop)
        self.sprites = [self._sprite(c) for c in self.colors]

    def _sprite(self, color):
        key = (color, self.bar_w, self.bar_h)
        if key in MovingBar._sprites:
            return MovingBar._sprites[key]
        pad = 16
        w, h = self.bar_w + pad * 2, self.bar_h + pad * 2
        big = pygame.Surface((w * SS, h * SS), pygame.SRCALPHA)
        glow = pygame.Surface(big.get_size(), pygame.SRCALPHA)
        r = pygame.Rect(pad * SS - 6 * SS, pad * SS - 6 * SS, (self.bar_w + 12) * SS, (self.bar_h + 12) * SS)
        pygame.draw.rect(glow, (*color, 110), r, border_radius=r.height // 2)
        big.blit(blur(glow, 10), (0, 0))
        body = pygame.Rect(pad * SS, pad * SS, self.bar_w * SS, self.bar_h * SS)
        pygame.draw.rect(big, color, body, border_radius=body.height // 2)
        hl = pygame.Rect(body.x + body.height // 2, body.y + 3 * SS, body.width - body.height, 5 * SS)
        pygame.draw.rect(big, mix_white(color, 0.5), hl, border_radius=hl.height // 2)
        sprite = pygame.transform.smoothscale(big, (w, h))
        MovingBar._sprites[key] = sprite
        return sprite

    def _bar_rects(self):
        out = []
        for i, color in enumerate(self.colors):
            x = (i * self.spacing + self.t) % self.loop - self.bar_w
            out.append((pygame.Rect(x, self.y - self.bar_h / 2, self.bar_w, self.bar_h), color, i))
        return out

    def update(self, dt):
        self.t = (self.t + self.speed * dt) % self.loop

    def draw(self, screen, cam_y):
        for rect, _color, i in self._bar_rects():
            screen.blit(self.sprites[i], (rect.x - 16, rect.y - 16 - cam_y))

    def collides(self, ball):
        for rect, color, _i in self._bar_rects():
            nx = max(rect.left, min(ball.x, rect.right))
            ny = max(rect.top, min(ball.y, rect.bottom))
            if math.hypot(ball.x - nx, ball.y - ny) < ball.radius * 0.85 and color != ball.color:
                return True
        return False


class ColorChanger(Obstacle):
    """دائرة صغيرة متعددة الألوان تدور: تغيّر لون الكرة عند لمسها."""

    def __init__(self, x, y):
        super().__init__(x, y)
        self.r = 17
        self.used = False
        self.t = 0.0
        self.sprite = self._build()

    def _build(self):
        pad = 10
        size = (self.r + pad) * 2
        big = size * SS
        c = big / 2
        surf = pygame.Surface((big, big), pygame.SRCALPHA)
        glow = pygame.Surface((big, big), pygame.SRCALPHA)
        pygame.draw.circle(glow, (255, 255, 255, 90), (c, c), (self.r + 5) * SS)
        surf.blit(blur(glow, 8), (0, 0))
        r_mid = self.r * SS * 0.62
        for k, color in enumerate(GAME_COLORS):
            arc_pill(surf, c, c, r_mid, self.r * SS * 0.76, k * 90 + 7, (k + 1) * 90 - 7, color)
        pygame.draw.circle(surf, WHITE, (c, c), self.r * SS * 0.2)
        return pygame.transform.smoothscale(surf, (size, size))

    def update(self, dt):
        self.t += dt

    def draw(self, screen, cam_y):
        if self.used:
            return
        img = pygame.transform.rotozoom(self.sprite, self.t * 90, 1.0)
        screen.blit(img, img.get_rect(center=(self.x, self.y - cam_y)))

    def try_pick(self, ball):
        """ترجع True إذا الكرة لمستها (ويتغير لون الكرة)."""
        if self.used:
            return False
        if math.hypot(ball.x - self.x, ball.y - self.y) < self.r + ball.radius:
            self.used = True
            ball.color = random.choice([c for c in GAME_COLORS if c != ball.color])
            return True
        return False


class OrbitOrbs(Obstacle):
    """كرات ملونة تدور على مدار حول مركز (عقبة المستوى الثالث).
    الكرة تمر من الكرات اللي بلونها، وتموت إذا لمست كرة بلون مختلف."""
    _orb_sprites = {}

    def __init__(self, x, y, orbit=118, count=6, orb_r=15, speed=95, direction=1):
        super().__init__(x, y)
        self.orbit = orbit
        self.count = count
        self.orb_r = orb_r
        self.speed = speed * direction
        self.angle = random.uniform(0, 360)
        self.colors = [GAME_COLORS[i % len(GAME_COLORS)] for i in range(count)]
        self.track = self._build_track()

    def _build_track(self):
        size = (self.orbit + self.orb_r + 8) * 2
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        c = size // 2
        pygame.draw.circle(surf, (255, 255, 255, 38), (c, c), self.orbit, 2)
        pygame.draw.circle(surf, (255, 255, 255, 18), (c, c), self.orbit, 12)
        return surf

    def _orb_sprite(self, color):
        key = (color, self.orb_r)
        if key not in OrbitOrbs._orb_sprites:
            pad = 14
            size = (self.orb_r + pad) * 2
            big = size * SS
            c = big / 2
            glow = pygame.Surface((big, big), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*color, 140), (c, c), (self.orb_r + 6) * SS)
            surf = pygame.Surface((big, big), pygame.SRCALPHA)
            surf.blit(blur(glow, 8), (0, 0))
            pygame.draw.circle(surf, color, (c, c), self.orb_r * SS)
            pygame.draw.circle(surf, mix_white(color, 0.55), (c - self.orb_r * SS * 0.3, c - self.orb_r * SS * 0.3),
                               self.orb_r * SS * 0.3)
            OrbitOrbs._orb_sprites[key] = pygame.transform.smoothscale(surf, (size, size))
        return OrbitOrbs._orb_sprites[key]

    def _positions(self):
        for i, color in enumerate(self.colors):
            a = math.radians(self.angle + i * 360 / self.count)
            yield self.x + self.orbit * math.cos(a), self.y - self.orbit * math.sin(a), color

    def update(self, dt):
        self.angle = (self.angle + self.speed * dt) % 360

    def draw(self, screen, cam_y):
        screen.blit(self.track, self.track.get_rect(center=(self.x, self.y - cam_y)))
        for px, py, color in self._positions():
            spr = self._orb_sprite(color)
            screen.blit(spr, spr.get_rect(center=(px, py - cam_y)))

    def collides(self, ball):
        for px, py, color in self._positions():
            if color != ball.color and math.hypot(ball.x - px, ball.y - py) < self.orb_r + ball.radius * 0.8:
                return True
        return False
