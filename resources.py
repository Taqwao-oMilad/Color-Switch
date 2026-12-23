"""تحميل الصور والخطوط مرة واحدة وإعطاؤها لباقي الكلاسات."""
import os
import pygame
from settings import IMG_DIR, FONT_PATH, WIDTH, HEIGHT, BACKGROUNDS


class Resources:
    def __init__(self):
        self._cache = {}
        self._fonts = {}

    def image(self, name, width=None, height=None):
        """يحمّل صورة (مع تغيير حجمها بنسبة ثابتة إذا حددنا عرض أو ارتفاع)."""
        key = (name, width, height)
        if key in self._cache:
            return self._cache[key]
        img = pygame.image.load(os.path.join(IMG_DIR, name)).convert_alpha()
        w, h = img.get_size()
        if width and not height:
            height = int(h * width / w)
        elif height and not width:
            width = int(w * height / h)
        if width and height:
            img = pygame.transform.smoothscale(img, (width, height))
        self._cache[key] = img
        return img

    def background(self, name):
        key = ("bg", name)
        if key not in self._cache:
            img = pygame.image.load(os.path.join(IMG_DIR, name)).convert()
            self._cache[key] = pygame.transform.smoothscale(img, (WIDTH, HEIGHT))
        return self._cache[key]

    def background_for(self, key):
        """خلفية الشاشة حسب المفتاح في settings.BACKGROUNDS (menu, levels, game, win, lose ...)."""
        return self.background(BACKGROUNDS.get(key) or BACKGROUNDS["menu"])

    def font(self, size):
        if size not in self._fonts:
            if os.path.exists(FONT_PATH):
                self._fonts[size] = pygame.font.Font(FONT_PATH, size)
            else:
                self._fonts[size] = pygame.font.SysFont("arial", size, bold=True)
        return self._fonts[size]
