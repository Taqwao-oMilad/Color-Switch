"""شاشة الفوز: صورة congrats.png + النتيجة + أزرار PNG."""
import math
from settings import WIDTH, WHITE, LEVELS
from screen import Screen
from ui import Button, draw_text


class WinScreen(Screen):
    def __init__(self, game, level_number, score):
        super().__init__(game)
        self.level_number = level_number
        self.score = score
        self.t = 0.0
        self.bg = self.res.background_for("win")
        self.banner = self.res.image("congrats.png", width=400)
        self.star_icon = self.res.image("star.png", width=30)
        cx = WIDTH // 2
        self.buttons = []
        y = 610          # ارتفاع الصف العلوي
        side = 100       # بعد كل زر على منتصف الشاشة
        row_gap = 85     # المسافة بين الصف و Home
        has_next = level_number + 1 in LEVELS
        # لو ما فيش مستوى تالي، Play Again يقعد في النص
        again_x = cx - side if has_next else cx
        self.buttons.append(Button(self.res.image("btn_play_again.png", width=205), (again_x, y), self.again))
        if has_next:
            self.buttons.append(Button(self.res.image("btn_next.png", width=205), (cx + side, y), self.next_level))
        self.buttons.append(Button(self.res.image("btn_home.png", width=210), (cx, y + row_gap), self.home))

        # نقص مساحة الضغط الشفافة باش الأزرار ما تتداخلش
        for b in self.buttons:
            b.rect = b.rect.inflate(182 - b.rect.width, 72 - b.rect.height)

    def next_level(self):
        self.sound.play("click")
        self.game.start_level(self.level_number + 1)

    def again(self):
        self.sound.play("click")
        self.game.start_level(self.level_number)

    def home(self):
        self.sound.play("click")
        self.game.show_menu()

    def handle_event(self, event):
        for b in self.buttons:
            b.handle_event(event)

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        bob = math.sin(self.t * 2.5) * 6
        surface.blit(self.banner, self.banner.get_rect(center=(WIDTH // 2, 270 + bob)))
        if self.level_number + 1 in LEVELS:
            draw_text(surface, f"Level {self.level_number} Complete", self.res.font(18), (225, 220, 250),
                      center=(WIDTH // 2, 430))
        else:
            draw_text(surface, "All levels complete!", self.res.font(18), (255, 205, 60),
                      center=(WIDTH // 2, 430))
        draw_text(surface, "Final Score", self.res.font(24), WHITE, center=(WIDTH // 2, 480))
        surface.blit(self.star_icon, self.star_icon.get_rect(center=(WIDTH // 2 - 45, 535)))
        draw_text(surface, str(self.score), self.res.font(38), WHITE, center=(WIDTH // 2 + 15, 535))
        for b in self.buttons:
            b.draw(surface)
