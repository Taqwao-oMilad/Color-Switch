"""شاشة الإعدادات: Music و Sound و Help."""
import pygame
from settings import WIDTH, HEIGHT, WHITE, YELLOW, PANEL
from screen import Screen
from ui import Button, ToggleButton, draw_text

HELP_LINES = [
    "Tap / SPACE  =  jump",
    "Pass only through your",
    "own color.",
    "Touch the color circle",
    "to change your color.",
    "Collect all the stars",
    "to win the level!",
]


class OptionsScreen(Screen):
    def __init__(self, game):
        super().__init__(game)
        self.bg = self.res.background_for("options")
        self.panel = self.res.image("options_panel.png")
        # نحسب أماكن العناصر من الإطار "المرئي" للوحة (بدون الحواف الشفافة اللي في الصورة)،
        # فلو بدّلت صورة options_panel.png بصورة أكبر أو بحواف شفافة تبقى الأيقونات جوّا الإطار.
        vis = self.panel.get_bounding_rect(min_alpha=40)
        self.panel_rect = self.panel.get_rect(topleft=(WIDTH // 2 - vis.centerx, HEIGHT // 2 - vis.centery))
        vr = vis.move(self.panel_rect.topleft)
        self.show_help = False
        self.rows = []
        on, off = self.res.image("toggle_on.png", width=110), self.res.image("toggle_off.png", width=110)
        sm = self.sound
        icon_x = vr.left + max(70, int(vr.w * 0.19))        # مركز الأيقونة (داخل الإطار)
        toggle_x = vr.right - max(80, int(vr.w * 0.22))     # مركز المفتاح / زر Open
        ys = [vr.top + int(vr.h * f) for f in (0.30, 0.49, 0.68)]
        back_y = vr.top + int(vr.h * 0.87)

        def row(label, icon_name, y):
            icon = self.res.image(icon_name, width=76)
            self.rows.append((label, icon, (icon_x, y)))

        row("Music", "icon_music.png", ys[0])
        row("Sound", "icon_sound.png", ys[1])
        row("Help", "icon_help.png", ys[2])

        self.buttons = [
            ToggleButton(on, off, (toggle_x, ys[0]), sm.music_on, sm.set_music),
            ToggleButton(on, off, (toggle_x, ys[1]), sm.sound_on, sm.set_sound),
            Button(self._help_btn_image(), (toggle_x, ys[2]), self.open_help),
            Button(self.res.image("btn_back.png", width=230), (vr.centerx, back_y), self.back),
        ]

    def _help_btn_image(self):
        """زر صغير مكتوب عليه Open (نرسمه مرة وحدة على سطح)."""
        surf = pygame.Surface((110, 46), pygame.SRCALPHA)
        pygame.draw.rect(surf, (26, 16, 70), surf.get_rect(), border_radius=18)
        pygame.draw.rect(surf, (140, 60, 235), surf.get_rect(), 3, border_radius=18)
        label = self.res.font(18).render("Open", True, WHITE)
        surf.blit(label, label.get_rect(center=surf.get_rect().center))
        return surf

    def open_help(self):
        self.sound.play("click")
        self.show_help = True

    def back(self):
        self.sound.play("click")
        self.game.show_menu()

    def handle_event(self, event):
        if self.show_help:
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.show_help = False
            return
        for b in self.buttons:
            if b.handle_event(event):
                if isinstance(b, ToggleButton):
                    self.sound.play("click")
                return

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 20, 120))
        surface.blit(dim, (0, 0))
        surface.blit(self.panel, self.panel_rect)
        for label, icon, pos in self.rows:
            surface.blit(icon, icon.get_rect(center=pos))
            draw_text(surface, label, self.res.font(22), WHITE, topleft=(pos[0] + 50, pos[1] - 18))
        for b in self.buttons:
            b.draw(surface, hoverable=not self.show_help)
        if self.show_help:
            self._draw_help(surface)

    def _draw_help(self, surface):
        dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        dim.fill((0, 0, 20, 215))
        surface.blit(dim, (0, 0))
        box = pygame.Rect(0, 0, 340, 400)
        box.center = (WIDTH // 2, HEIGHT // 2)
        pygame.draw.rect(surface, PANEL, box, border_radius=26)
        pygame.draw.rect(surface, (140, 60, 235), box, 3, border_radius=26)
        draw_text(surface, "How to play", self.res.font(26), YELLOW, center=(box.centerx, box.top + 45))
        y = box.top + 100
        for line in HELP_LINES:
            draw_text(surface, line, self.res.font(17), WHITE, center=(box.centerx, y))
            y += 34
        draw_text(surface, "tap to close", self.res.font(16), (160, 150, 210),
                  center=(box.centerx, box.bottom - 26))
