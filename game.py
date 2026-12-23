"""كلاس Game: يدير النافذة والحلقة الرئيسية والتنقل بين الشاشات والتقدم.

اللعبة تترسم على سطح منطقي ثابت (WIDTH x HEIGHT) ثم يتصغر لحجم النافذة،
وتغيير WINDOW_SCALE في settings.py يغيّر حجم النافذة بدون ما يتأثر باقي الكود."""
import os
import pygame
import ui
from settings import WIDTH, HEIGHT, FPS, WINDOW_SCALE, TASKBAR_SPACE
from resources import Resources
from sound_manager import SoundManager
from menu_screen import MenuScreen
from level_select_screen import LevelSelectScreen
from options_screen import OptionsScreen
from game_screen import GameScreen
from game_over_screen import GameOverScreen
from win_screen import WinScreen
from exit_dialog import ExitDialog


class Game:
    def __init__(self):
        pygame.init()
        self.scale = self._choose_scale()
        size = (int(WIDTH * self.scale), int(HEIGHT * self.scale))
        self._place_window(size)
        self.window = pygame.display.set_mode(size, pygame.NOFRAME)     # نافذة بدون إطار
        self.screen = pygame.Surface((WIDTH, HEIGHT))      # السطح المنطقي اللي تترسم عليه الشاشات
        pygame.display.set_caption("Color Switch")
        self.clock = pygame.time.Clock()
        self.running = True

        self.res = Resources()
        self.sound = SoundManager()
        # التقدم: المستويات المنتهية، أفضل نتيجة، وعدد المحاولات لكل مستوى
        self.progress = {"done": set(), "best": {}, "tries": {}}

        self.current = None
        self.dialog_open = False
        self.exit_btn = ui.Button(self.res.image("icon_exit_btn.png", width=54), (WIDTH - 36, 38), self.ask_exit)
        self.exit_dialog = ExitDialog(self)
        self._cursor_hand = False
        self.show_menu()

    def _choose_scale(self):
        """نصغّر النافذة تلقائيًا إذا شاشة الجهاز صغيرة."""
        try:
            desktop_h = pygame.display.get_desktop_sizes()[0][1]
            return min(WINDOW_SCALE, (desktop_h - TASKBAR_SPACE) / HEIGHT)
        except (pygame.error, IndexError):
            return WINDOW_SCALE

    @staticmethod
    def _place_window(size):
        """نحط النافذة في وسط الشاشة (فوق شريط المهام) لأنها بدون إطار وما تتحرك."""
        try:
            dw, dh = pygame.display.get_desktop_sizes()[0]
            x = max(0, (dw - size[0]) // 2)
            y = max(0, (dh - TASKBAR_SPACE + 8 - size[1]) // 2)
            os.environ["SDL_VIDEO_WINDOW_POS"] = f"{x},{y}"
        except (pygame.error, IndexError):
            os.environ["SDL_VIDEO_CENTERED"] = "1"

    def ask_exit(self):
        self.sound.play("click")
        self.dialog_open = True
        self.exit_dialog.open()

    def _set_screen(self, screen):
        self.current = screen
        self.sound.play_music(screen.music_key)

    # ---------- التنقل بين الشاشات ----------
    def show_menu(self):
        self._set_screen(MenuScreen(self))

    def show_level_select(self):
        self._set_screen(LevelSelectScreen(self))

    def show_options(self):
        self._set_screen(OptionsScreen(self))

    def start_level(self, number):
        self.progress["tries"][number] = self.progress["tries"].get(number, 0) + 1
        self._set_screen(GameScreen(self, number))

    def show_game_over(self, number, score):
        self._save_best(number, score)
        self._set_screen(GameOverScreen(self, number, score))

    def show_win(self, number, score):
        self._save_best(number, score)
        self.progress["done"].add(number)
        self._set_screen(WinScreen(self, number, score))

    def _save_best(self, number, score):
        if score > self.progress["best"].get(number, 0):
            self.progress["best"][number] = score

    def rating(self, number):
        """تقييم المستوى 0-3 نجوم حسب عدد المحاولات اللي احتاجها اللاعب."""
        if number not in self.progress["done"]:
            return 0
        tries = self.progress["tries"].get(number, 1)
        return 3 if tries <= 1 else 2 if tries <= 3 else 1

    # ---------- الحلقة الرئيسية ----------
    def _to_logical(self, event):
        """يحوّل إحداثيات الماوس من النافذة الصغيرة إلى السطح المنطقي."""
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION):
            data = dict(event.dict)
            data["pos"] = (event.pos[0] / self.scale, event.pos[1] / self.scale)
            return pygame.event.Event(event.type, data)
        return event

    def run(self):
        while self.running:
            dt = min(self.clock.tick(FPS) / 1000, 0.05)
            mx, my = pygame.mouse.get_pos()
            ui.set_mouse((mx / self.scale, my / self.scale) if pygame.mouse.get_focused() else (-9999, -9999))
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    continue
                ev = self._to_logical(event)
                if self.dialog_open:
                    self.exit_dialog.handle_event(ev)
                elif not self.exit_btn.handle_event(ev):
                    self.current.handle_event(ev)
            if not self.dialog_open:                 # اللعبة تتجمد وقت مربع الخروج
                self.current.update(dt)
            self.current.draw(self.screen)
            self.exit_btn.draw(self.screen, hoverable=not self.dialog_open)
            if self.dialog_open:
                self.exit_dialog.draw(self.screen)
            self._update_cursor()
            if self.window.get_size() == self.screen.get_size():
                self.window.blit(self.screen, (0, 0))
            else:
                pygame.transform.smoothscale(self.screen, self.window.get_size(), self.window)
            pygame.display.flip()
        pygame.quit()

    def _update_cursor(self):
        """مؤشر اليد فوق أي زر، وسهم عادي غير كذا."""
        hand = ui.consume_hover()
        if hand != self._cursor_hand:
            self._cursor_hand = hand
            try:
                pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_HAND if hand else pygame.SYSTEM_CURSOR_ARROW)
            except pygame.error:
                pass
