"""شاشة اللعب (HUD + المستوى + قائمة الإيقاف)."""
import pygame
from settings import WIDTH, HEIGHT, WHITE, YELLOW, CYAN, BACKGROUNDS
from screen import Screen
from ui import Button, draw_text
from level import Level


class GameScreen(Screen):
    def __init__(self, game, level_number):
        super().__init__(game)
        self.level_number = level_number
        self.level = Level(level_number, self.res)
        self.bg = self.res.background_for(f"game_{level_number}" if f"game_{level_number}" in BACKGROUNDS else "game")
        self.music_key = f"level_{level_number}"
        self.paused = False
        self.slow_fx = self._make_slow_fx()
        self.star_icon = self.res.image("star.png", width=26)
        self.pause_btn = Button(self.res.image("icon_pause_btn.png", width=66), (44, 42), self.pause)
        self.resume_btn = Button(self.res.image("icon_play_btn.png", width=100), (WIDTH // 2 - 65, 430), self.resume)
        self.home_btn = Button(self.res.image("icon_home_btn.png", width=100), (WIDTH // 2 + 65, 430), self.go_home)
        self.end_timer = None        # تأخير بسيط بعد الخسارة/الفوز قبل تغيير الشاشة
        self.end_type = None

    @staticmethod
    def _make_slow_fx():
        """إطار سماوي ناعم يظهر أثناء تأثير كريستالة الزمن."""
        fx = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        for i in range(36):
            a = int(110 * (1 - i / 36) ** 2)
            pygame.draw.rect(fx, (*CYAN, a), (i, i, WIDTH - 2 * i, HEIGHT - 2 * i), 1)
        return fx

    def pause(self):
        self.sound.play("click")
        self.paused = True
        self.sound.duck(True)

    def resume(self):
        self.sound.play("click")
        self.paused = False
        self.sound.duck(False)

    def go_home(self):
        self.sound.play("click")
        self.game.show_menu()

    def handle_event(self, event):
        if self.paused:
            self.resume_btn.handle_event(event)
            self.home_btn.handle_event(event)
            return
        if self.end_type:
            return
        if self.pause_btn.handle_event(event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._tap()
        elif event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_SPACE, pygame.K_UP):
                self._tap()
            elif event.key in (pygame.K_ESCAPE, pygame.K_p):
                self.pause()

    def _tap(self):
        self.level.tap()
        self.sound.play("jump")

    def update(self, dt):
        if self.paused:
            return
        if self.end_type:
            self.end_timer -= dt
            if self.end_timer <= 0:
                if self.end_type == "hit":
                    self.game.show_game_over(self.level_number, self.level.score)
                else:
                    self.game.show_win(self.level_number, self.level.score)
            return
        for ev in self.level.update(dt):
            if ev in ("star", "switch"):
                self.sound.play(ev)
            elif ev == "crystal":
                self.sound.play("power")
            elif ev == "hit":
                self.sound.play("hit")
                self.end_type, self.end_timer = "hit", 0.6
            elif ev == "win":
                self.sound.play("win")
                self.end_type, self.end_timer = "win", 0.8

    def draw(self, surface):
        surface.blit(self.bg, (0, 0))
        self.level.draw(surface)
        self._draw_hud(surface)
        if self.end_type == "hit":
            flash = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            flash.fill((255, 40, 120, 70))
            surface.blit(flash, (0, 0))
        if self.level.slow_left > 0:
            self.slow_fx.set_alpha(int(255 * min(1.0, self.level.slow_left / 0.6)))
            surface.blit(self.slow_fx, (0, 0))
        if self.level.ball.idle and not self.paused and not self.end_type:
            ball_sy = self.level.ball.anchor_y - self.level.cam_y
            draw_text(surface, "TAP to jump", self.res.font(20), WHITE,
                      center=(WIDTH // 2, min(ball_sy + 60, 760)), glow=(140, 60, 235))
        if self.paused:
            dim = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            dim.fill((0, 0, 20, 200))
            surface.blit(dim, (0, 0))
            draw_text(surface, "Paused", self.res.font(38), WHITE, center=(WIDTH // 2, 330),
                      glow=(140, 60, 235))
            self.resume_btn.draw(surface)
            self.home_btn.draw(surface)

    def _draw_hud(self, surface):
        self.pause_btn.draw(surface, hoverable=not self.paused and not self.end_type)
        draw_text(surface, f"Level {self.level_number}", self.res.font(22), WHITE, center=(WIDTH // 2, 32))
        # نقاط تقدم النجوم
        total = self.level.total_stars
        gap = 26
        x0 = WIDTH // 2 - (total - 1) * gap / 2
        for i in range(total):
            pos = (int(x0 + i * gap), 66)
            if i < self.level.collected:
                pygame.draw.circle(surface, YELLOW, pos, 8)
            else:
                pygame.draw.circle(surface, (150, 150, 190), pos, 8, 2)
        # النتيجة
        surface.blit(self.star_icon, self.star_icon.get_rect(center=(WIDTH - 76, 94)))
        draw_text(surface, str(self.level.score), self.res.font(22), WHITE, topleft=(WIDTH - 58, 78))
        if self.level.slow_left > 0:                       # شريط الوقت المتبقي لتأثير الكريستالة
            frac = self.level.slow_left / 4.0
            pygame.draw.rect(surface, (40, 60, 110), (WIDTH // 2 - 50, 90, 100, 8), border_radius=4)
            pygame.draw.rect(surface, CYAN, (WIDTH // 2 - 50, 90, int(100 * frac), 8), border_radius=4)
            draw_text(surface, "SLOW TIME", self.res.font(12), CYAN, center=(WIDTH // 2, 112))
