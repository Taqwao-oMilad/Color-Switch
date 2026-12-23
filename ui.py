"""عناصر الواجهة: الأزرار (مع hover ناعم + توهج) والنصوص."""
import pygame
from settings import WHITE

MOUSE = (-9999, -9999)      # مكان الماوس على السطح المنطقي (تحدّثه Game كل فريم)
_hover_flag = False         # هل فيه عنصر قابل للضغط تحت الماوس في هذا الفريم؟


def set_mouse(pos):
    global MOUSE
    MOUSE = pos


def mark_hover():
    global _hover_flag
    _hover_flag = True


def consume_hover():
    """Game تسألها آخر الفريم عشان تغيّر شكل المؤشر (يد / سهم)."""
    global _hover_flag
    flag, _hover_flag = _hover_flag, False
    return flag


def blur(surface, factor=6):
    w, h = surface.get_size()
    small = pygame.transform.smoothscale(surface, (max(1, w // factor), max(1, h // factor)))
    return pygame.transform.smoothscale(small, (w, h))


class Hover:
    """قيمة 0..1 ترتفع بنعومة لما الماوس داخل المنطقة وتنزل لما يطلع."""

    def __init__(self, speed=8.0):
        self.v = 0.0
        self.speed = speed
        self._last = None

    def update(self, inside):
        now = pygame.time.get_ticks()
        dt = 0.0 if self._last is None else min((now - self._last) / 1000, 0.05)
        self._last = now
        step = self.speed * dt
        self.v = min(1.0, self.v + step) if inside else max(0.0, self.v - step)
        return self.v * self.v * (3 - 2 * self.v)       # smoothstep


def glow_color_of(image):
    """لون التوهج = متوسط لون الصورة مرفوعًا للسطوع."""
    r, g, b, _a = pygame.transform.average_color(image, consider_alpha=True)
    m = max(r, g, b, 1)
    r, g, b = (int(c * 255 / m) for c in (r, g, b))
    return tuple(int(c + (255 - c) * 0.2) for c in (r, g, b))


class Button:
    """زر بصورة. عند الضغط عليه يستدعي دالة callback.
    Hover: الزر يرتفع ويكبر بنعومة ويتوهج حوله."""
    HOVER_SCALE = 0.09
    HOVER_LIFT = 7

    def __init__(self, image, center, callback, glow_color=None):
        self.image = image
        self.rect = image.get_rect(center=center)
        self.callback = callback
        self.pressed = False
        self.glow_color = glow_color
        self.hover = Hover()
        self._glows = {}
        self._scaled = {}

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos):
                self.pressed = True
                return True            # الحدث انستعمل
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was = self.pressed
            self.pressed = False
            if was and self.rect.collidepoint(event.pos):
                self.callback()
                return True
        return False

    def _glow(self, img):
        key = id(img)
        if key not in self._glows:
            pad = 28
            base = pygame.Surface((img.get_width() + pad * 2, img.get_height() + pad * 2), pygame.SRCALPHA)
            base.blit(img, (pad, pad))
            color = self.glow_color or glow_color_of(img)
            sil = pygame.mask.from_surface(base, 40).to_surface(setcolor=(*color, 255), unsetcolor=(0, 0, 0, 0))
            wide, tight = blur(sil, 7), blur(sil, 3)
            glow = pygame.Surface(base.get_size(), pygame.SRCALPHA)
            glow.blit(wide, (0, 0))
            glow.blit(wide, (0, 0))
            glow.blit(tight, (0, 0))
            self._glows[key] = (img, glow)          # نحتفظ بالصورة عشان id ما يتكرر
        return self._glows[key][1]

    def _scaled_img(self, img, s):
        q = round(s, 2)
        key = (id(img), q)
        if key not in self._scaled:
            w, h = img.get_size()
            self._scaled[key] = img if q == 1.0 else pygame.transform.smoothscale(img, (int(w * q), int(h * q)))
        return self._scaled[key]

    def draw(self, screen, hoverable=True, dy=0):
        inside = hoverable and self.rect.collidepoint(MOUSE)
        if inside:
            mark_hover()
        t = self.hover.update(inside)
        img = self.image
        s = 1 + self.HOVER_SCALE * t
        if self.pressed:
            s *= 0.93
        center = (self.rect.centerx, self.rect.centery - self.HOVER_LIFT * t + dy)
        if t > 0.01:
            glow = self._glow(img)
            pulse = 0.82 + 0.18 * pygame.math.Vector2(1, 0).rotate(pygame.time.get_ticks() * 0.35).x
            glow.set_alpha(int(255 * t * pulse))
            screen.blit(glow, glow.get_rect(center=center))
        sc = self._scaled_img(img, s)
        screen.blit(sc, sc.get_rect(center=center))


class ToggleButton(Button):
    """مفتاح ON / OFF بصورتين: on_image و off_image. الدالة callback تاخذ الحالة الجديدة."""

    def __init__(self, on_image, off_image, center, state, callback):
        super().__init__(on_image if state else off_image, center, self._flip)
        self.on_image = on_image
        self.off_image = off_image
        self.state = state
        self.on_change = callback

    def _flip(self):
        self.state = not self.state
        self.image = self.on_image if self.state else self.off_image
        self.on_change(self.state)


class TextButton(Button):
    """زر نصي مدور (Try Again / Home / Yes / No) بالألوان نفسها."""

    def __init__(self, text, font, center, size, color, callback, icon=None):
        surf = pygame.Surface(size, pygame.SRCALPHA)
        r = surf.get_rect()
        pygame.draw.rect(surf, color, r, border_radius=r.height // 2)
        light = tuple(min(255, c + 45) for c in color)
        pygame.draw.rect(surf, light, r, width=2, border_radius=r.height // 2)
        label = font.render(text, True, WHITE)
        total = label.get_width() + (icon.get_width() + 10 if icon else 0)
        x = (r.width - total) // 2
        if icon:
            surf.blit(icon, icon.get_rect(midleft=(x, r.centery)))
            x += icon.get_width() + 10
        surf.blit(label, label.get_rect(midleft=(x, r.centery)))
        super().__init__(surf, center, callback, glow_color=light)


def draw_text(screen, text, font, color, center=None, topleft=None, topright=None, glow=None):
    surf = font.render(text, True, color)
    if glow:
        g = font.render(text, True, glow)
        g.set_alpha(110)
        for dx, dy in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            rect = g.get_rect()
            if center:
                rect.center = (center[0] + dx, center[1] + dy)
            elif topleft:
                rect.topleft = (topleft[0] + dx, topleft[1] + dy)
            screen.blit(g, rect)
    rect = surf.get_rect()
    if center:
        rect.center = center
    elif topleft:
        rect.topleft = topleft
    elif topright:
        rect.topright = topright
    screen.blit(surf, rect)
    return rect
