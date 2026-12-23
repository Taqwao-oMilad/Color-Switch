"""الإعدادات والثوابت العامة للعبة."""
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "assets", "images")
SND_DIR = os.path.join(BASE_DIR, "assets", "sounds")
MUSIC_DIR = os.path.join(BASE_DIR, "assets", "music")
FONT_PATH = os.path.join(BASE_DIR, "assets", "fonts", "Poppins-Bold.ttf")

WIDTH, HEIGHT = 450, 800     # الحجم المنطقي (اللي تترسم عليه الشاشات)
WINDOW_SCALE = 1.0           # حجم النافذة الحقيقي = الحجم المنطقي * هذا الرقم (يصغر تلقائيًا لو الشاشة صغيرة)
TASKBAR_SPACE = 64           # مساحة نتركها لشريط المهام عند حساب حجم النافذة (النافذة بدون إطار)
FPS = 60

# ألوان اللعبة (نفس ألوان التصميم)
CYAN = (23, 212, 245)
MAGENTA = (240, 24, 154)
YELLOW = (255, 197, 40)
PURPLE = (147, 51, 234)
GAME_COLORS = [CYAN, MAGENTA, YELLOW, PURPLE]

WHITE = (255, 255, 255)
DARK = (8, 8, 32)
PANEL = (22, 18, 56)
BTN_PURPLE = (140, 50, 235)
BTN_PINK = (240, 30, 150)

# الفيزياء
BALL_RADIUS = 13
POINTS_PER_STAR = 50

# إعدادات المستويات: عدد النجوم، سرعة الدوران، الجاذبية، قوة القفزة، وجود قضبان
LEVELS = {
    1: {
        "name": "Neon Circles",
        "stars": 3,
        "ring_speed": 38,
        "gravity": 1250,
        "jump": 500,
        "bars": False,
        "bar_speed": 0,
    },
    2: {
        "name": "Orbit Challenge",
        "stars": 5,
        "ring_speed": 55,
        "gravity": 1350,
        "jump": 520,
        "bars": True,
        "bar_speed": 110,
    },
    3: {
        "name": "Cosmic Storm",
        "stars": 7,
        "ring_speed": 70,
        "gravity": 1400,
        "jump": 540,
        "bars": True,
        "bar_speed": 150,
        # ترتيب المراحل السبع: ring حلقة / bars حلقة+قضبان / orbit كرات تدور /
        # twin حلقتين متعاكستين / orbit_bars / twin_bars
        "stages": ["ring", "bars", "orbit", "twin", "orbit_bars", "twin", "twin_bars"],
        # المراحل اللي قبلها "كريستالة الزمن" (تبطّئ كل العقبات 4 ثواني)
        "crystals": [3, 5, 6],
        # الحلقتين المزدوجتين: False = دوران متعاكس (الافتراضي)، True = معًا وألوانهم متطابقة
        "twin_sync": False,
        # سرعتا الحلقة الخارجية والداخلية (درجة/ثانية). النسبة 1:3 مقصودة: كل ~2 ثانية
        # تتطابق الألوان بين الحلقتين، وفي كل مرة بلون مختلف (4 ألوان بالدور).
        "twin_speeds": (45, 135),
    },
}

# ================= الموسيقى =================
# كل مفتاح = اسم ملف داخل assets/music (بدون امتداد، يقبل mp3 / ogg / wav).
# غيّر الاسم هنا لو سميت ملفك باسم ثاني، أو حط ملفك بنفس الاسم وخلاص.
# مفاتيح اختيارية: "levels" "options" "win" "lose" (لو ما ذكرتها تستعمل موسيقى "menu").
MUSIC = {
    "menu": "menu",          # الشاشة الرئيسية (+ اختيار المستوى + الإعدادات + الفوز + الخسارة)
    "level_1": "level_1",    # المستوى الأول (سهل)
    "level_2": "level_2",    # المستوى الثاني (متوسط)
    "level_3": "level_3",    # المستوى الثالث (صعب)
}
MUSIC_VOLUME = 0.35

# ================= الخلفيات =================
# كل شاشة لها صورة خلفية، الملفات داخل assets/images (غيّر الاسم أو بدّل الصورة نفسها).
# تقدر تضيف "game_1" أو "game_2" أو "game_3" لو تبي خلفية مختلفة لكل مستوى.
BACKGROUNDS = {
    "menu": "bg_menu.jpg",       # الشاشة الرئيسية
    "levels": "bg_levels.jpg",   # اختيار المستوى
    "options": "bg_menu.jpg",    # الإعدادات
    "game": "bg_game.jpg",       # اللعب
    "win": "bg_win.jpg",         # الفوز
    "lose": "bg_lose.jpg",       # الخسارة
}
