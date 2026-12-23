"""شاشة الخسارة: صورة game_over.png + النتيجة + أزرار PNG."""
import math
from settings import WIDTH, WHITE
from screen import Screen
from ui import Button, draw_text


class GameOverScreen(Screen):
    def __init__(self, game, level_number, score):
        super().__init__(game)
        self.level_number = level_number
        self.score = score
        self.t = 0.0
        self.bg = self.res.background_for("lose")
        self.title = self.res.image("game_over.png", width=330)
        self.star_icon = self.res.image("star.png", width=30)
        cx = WIDTH // 2
        self.retry_btn = Button(self.res.image("btn_try_again.png", width=250), (cx, 590), self.retry)
        self.home_btn = Button(self.res.image("btn_home.png", width=210), (cx, 672), self.home)

    def retry(self):
        self.sound.play("click")
        self.game.start_level(self.level_number)

    def home(self):
        self.sound.play("click")
        self.game.show_menu()

    def handle_event(self, event):
        self.retry_btn.handle_event(event)
        self.home_btn.handle_event(event)

    def update(self, dt):
        self.t += dt

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        bob = math.sin(self.t * 2) * 5
        surface.blit(self.title, self.title.get_rect(center=(WIDTH // 2, 270 + bob)))
        draw_text(surface, "Your Score", self.res.font(22), (225, 220, 250), center=(WIDTH // 2, 465))
        surface.blit(self.star_icon, self.star_icon.get_rect(center=(WIDTH // 2 - 50, 515)))
        draw_text(surface, str(self.score), self.res.font(40), WHITE, center=(WIDTH // 2 + 15, 515))
        self.retry_btn.draw(surface)
        self.home_btn.draw(surface)
