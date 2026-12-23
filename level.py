"""كلاس المستوى: يبني العقبات والنجوم من إعدادات settings.LEVELS ويدير منطق اللعب.

منطق اللعب:
- الكرة تبدأ تقفز في مكانها (بدون منصة) وتنتظر أول ضغطة.
- لما تاخذ نجمة ترجع تقفز في مكانها عند النجمة وتنتظر ضغطة اللاعب للمتابعة.
- تموت إذا لمست لون مختلف أو سقطت تحت الشاشة."""
import random
from settings import LEVELS, WIDTH, HEIGHT, GAME_COLORS, POINTS_PER_STAR, BALL_RADIUS
from ball import Ball
from obstacles import RotatingRing, MovingBar, ColorChanger, OrbitOrbs
from powerups import TimeCrystal
from star import Star

START_Y = 722             # ارتفاع نقطة البداية (مكان قفز الكرة)
FIRST_RING_Y = 300        # مركز أول حلقة
UNIT = 680                # المسافة بين كل مرحلة ومرحلة (حلقة + نجمة)
SLOW_TIME = 4.0           # مدة تأثير كريستالة الزمن بالثواني
SLOW_FACTOR = 0.45        # سرعة العقبات أثناء التأثير


class Level:
    def __init__(self, number, resources):
        self.number = number
        cfg = LEVELS[number]
        self.cfg = cfg
        self.total_stars = cfg["stars"]
        self.score = 0
        self.collected = 0
        self.finished = False

        self.ball = Ball(WIDTH // 2, START_Y, random.choice(GAME_COLORS), cfg["gravity"], cfg["jump"])
        self.cam_y = 0.0

        self.obstacles = []     # حلقات وقضبان
        self.changers = []
        self.stars = []
        self.pickups = []       # كريستالات الزمن (المستوى الثالث فقط)
        self.slow_left = 0.0
        star_img = resources.image("star.png", width=Star.SIZE)

        if cfg.get("stages"):
            self._build_stages(cfg, star_img)
            return
        for i in range(self.total_stars):
            y0 = FIRST_RING_Y - i * UNIT              # مركز الحلقة
            direction = 1 if i % 2 == 0 else -1       # الحلقات تتبادل اتجاه الدوران
            self.obstacles.append(RotatingRing(WIDTH / 2, y0, speed=cfg["ring_speed"], direction=direction))
            self.stars.append(Star(WIDTH / 2, y0 - 205, star_img))
            if cfg["bars"]:
                self.changers.append(ColorChanger(WIDTH / 2, y0 + 385))
                self.obstacles.append(MovingBar(y0 + 340, speed=cfg["bar_speed"], direction=-direction))
            else:
                self.changers.append(ColorChanger(WIDTH / 2, y0 + 250))

    def _build_stages(self, cfg, star_img):
        """مستوى بمراحل مخصصة (cfg["stages"]): كل مرحلة نوع عقبة مختلف."""
        speed = cfg["ring_speed"]
        y0 = FIRST_RING_Y
        prev_twin = False
        for i, kind in enumerate(cfg["stages"]):
            if i:
                # بعد الحلقة المزدوجة النجمة أعلى (240)، فنزيد المسافة عشان يبقى بين النجمة
                # وأول مغيّر لون نفس المسافة (90) ويكون فيه وقت للكرة قبل القضبان
                y0 -= UNIT + (35 if prev_twin else 0)
            d = 1 if i % 2 == 0 else -1
            bars = kind in ("bars", "orbit_bars", "twin_bars")
            twin = kind.startswith("twin")
            prev_twin = twin
            self.stars.append(Star(WIDTH / 2, y0 - (240 if twin else 205), star_img))
            if twin:
                # حلقتين كبار بدوران متعاكس، بينهم مسافة صغيرة وفراغ واسع في الوسط
                sync = cfg.get("twin_sync", False)
                # سرعتان بنسبة 1:3 عشان تتطابق الألوان بالدور (لو تساوت السرعتان تتطابق لونين فقط!)
                w_out, w_in = cfg.get("twin_speeds", (speed * 0.8, speed * 0.8))
                outer = RotatingRing(WIDTH / 2, y0, radius=172, thickness=24, speed=w_out, direction=d)
                inner = RotatingRing(WIDTH / 2, y0, radius=118, thickness=18, speed=w_in,
                                     direction=d if sync else -d)
                if sync:
                    inner.angle = outer.angle
                self.obstacles.extend([outer, inner])
            elif kind.startswith("orbit"):
                self.obstacles.append(OrbitOrbs(WIDTH / 2, y0, speed=speed * 1.4, direction=d))
            else:
                self.obstacles.append(RotatingRing(WIDTH / 2, y0, speed=speed, direction=d))
            if bars:
                # مغيّر اللون ثم القضيب بعده بمسافة كافية (80) عشان تلحق تتصرف بعد تغيّر اللون
                self.changers.append(ColorChanger(WIDTH / 2, y0 + 385))
                self.obstacles.append(MovingBar(y0 + 305, speed=cfg["bar_speed"], direction=-d))
            else:
                self.changers.append(ColorChanger(WIDTH / 2, y0 + (310 if twin else 250)))
            if i in cfg.get("crystals", ()):
                self.pickups.append(TimeCrystal(WIDTH / 2, y0 + (240 if twin else 215 if bars else 185)))

    def tap(self):
        self.ball.jump()

    def update(self, dt):
        """ترجع قائمة أحداث: 'star' 'switch' 'hit' 'win' عشان الشاشة تشغّل الصوت."""
        events = []
        if self.finished:
            return events
        self.ball.update(dt)
        scale = SLOW_FACTOR if self.slow_left > 0 else 1.0
        if self.slow_left > 0 and not self.ball.idle:
            self.slow_left = max(0.0, self.slow_left - dt)
        for o in self.obstacles:
            o.update(dt * scale)
        for c in self.changers:
            c.update(dt)
        for s in self.stars:
            s.update(dt)
        for p in self.pickups:
            p.update(dt)

        # الكاميرا تتبع الكرة للأعلى فقط
        self.cam_y = min(self.cam_y, self.ball.y - 450)

        for c in self.changers:
            if c.try_pick(self.ball):
                events.append("switch")
        for p in self.pickups:
            if p.try_collect(self.ball):
                self.slow_left = SLOW_TIME
                events.append("crystal")
        for s in self.stars:
            if s.try_collect(self.ball):
                self.collected += 1
                self.score += POINTS_PER_STAR
                events.append("star")
                self.ball.hold_at(s.y)           # الكرة تقف وتقفز في مكانها عند النجمة
        if self.collected >= self.total_stars:
            self.finished = True
            events.append("win")
            return events

        # الموت: لمس لون مختلف أو السقوط تحت الشاشة (ما نحسب الموت وهي تقفز في مكانها)
        if not self.ball.idle:
            if any(o.collides(self.ball) for o in self.obstacles):
                events.append("hit")
            elif self.ball.y - self.cam_y > HEIGHT + 40:
                events.append("hit")
        return events

    def draw(self, screen):
        cam = self.cam_y
        for c in self.changers:
            c.draw(screen, cam)
        for p in self.pickups:
            p.draw(screen, cam)
        for o in self.obstacles:
            o.draw(screen, cam)
        for s in self.stars:
            s.draw(screen, cam)
        self.ball.draw(screen, cam)
