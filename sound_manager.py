"""إدارة الأصوات والموسيقى (Music و Sound منفصلين).
المؤثرات في assets/sounds والموسيقى في assets/music، بصيغة wav أو ogg أو mp3.
أي ملف بنفس الاسم يشتغل مباشرة بدون تعديل كود (أسماء الموسيقى في settings.MUSIC)."""
import os
import pygame
from settings import SND_DIR, MUSIC_DIR, MUSIC, MUSIC_VOLUME

EXTENSIONS = (".ogg", ".mp3", ".wav")


def find_sound(name, folder=SND_DIR):
    if os.path.splitext(name)[1].lower() in EXTENSIONS:      # الاسم فيه امتداد
        path = os.path.join(folder, name)
        return path if os.path.exists(path) else None
    for ext in EXTENSIONS:
        path = os.path.join(folder, name + ext)
        if os.path.exists(path):
            return path
    return None


class SoundManager:
    NAMES = ["jump", "star", "switch", "hit", "win", "click", "power"]

    def __init__(self):
        self.sound_on = True
        self.music_on = True
        self.ready = True
        self.sounds = {}
        self.music_key = "menu"
        self.playing_path = None
        try:
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
        except pygame.error:
            self.ready = False      # بدون كرت صوت: اللعبة تشتغل بدون صوت
            return
        for name in self.NAMES:
            path = find_sound(name)
            if path:
                self.sounds[name] = pygame.mixer.Sound(path)

    def play(self, name):
        if self.ready and self.sound_on and name in self.sounds:
            self.sounds[name].play()

    def music_path(self, key):
        """يرجع مسار ملف الموسيقى للمفتاح (menu, level_1 ...) أو None."""
        name = MUSIC.get(key) or MUSIC.get("menu")
        if not name:
            return None
        return find_sound(name, MUSIC_DIR) or find_sound(name, SND_DIR)

    def play_music(self, key=None):
        """يشغّل موسيقى الشاشة. إذا نفس الملف يشتغل أصلًا ما يعيده (انتقال سلس بين الشاشات)."""
        if key is not None:
            self.music_key = key
        if not self.ready:
            return
        path = self.music_path(self.music_key)
        if not self.music_on or not path:
            pygame.mixer.music.stop()
            self.playing_path = None
            return
        if path == self.playing_path and pygame.mixer.music.get_busy():
            return
        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(MUSIC_VOLUME)
            pygame.mixer.music.play(-1, fade_ms=500)
            self.playing_path = path
        except pygame.error:
            self.playing_path = None

    def duck(self, on):
        """تخفيض صوت الموسيقى (وقت الإيقاف المؤقت)."""
        if self.ready:
            pygame.mixer.music.set_volume(MUSIC_VOLUME * (0.3 if on else 1.0))

    def set_music(self, on):
        self.music_on = on
        self.play_music()

    def set_sound(self, on):
        self.sound_on = on
