"""يولّد صور الواجهة PNG داخل assets/images (شغّله مرة واحدة: python make_ui_assets.py).
أي صورة منها تقدر تبدلها بصورتك بنفس الاسم وبنفس الامتداد png، واللعبة تستعملها مباشرة."""
import math
import os
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(BASE, "assets", "images")
FONT = os.path.join(BASE, "assets", "fonts", "Poppins-Bold.ttf")
SS = 4  # رسم بحجم أكبر ثم تصغير = حواف ناعمة

WHITE = (255, 255, 255, 255)
PANEL = (22, 18, 56, 255)
PURPLE_B = (140, 60, 235, 255)


def font(size):
    return ImageFont.truetype(FONT, size * SS)


def canvas(w, h):
    return Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))


def finish(im, name):
    w, h = im.size[0] // SS, im.size[1] // SS
    im.resize((w, h), Image.LANCZOS).save(os.path.join(IMG, name))
    print("saved", name)


def glow(im, color, radius):
    g = im.filter(ImageFilter.GaussianBlur(radius * SS))
    tint = Image.new("RGBA", im.size, color)
    tint.putalpha(g.getchannel("A").point(lambda v: int(v * 0.7)))
    out = Image.alpha_composite(tint, im)
    return out


# ---------- رسم الأيقونات (بيضاء) على lw x lh ----------
def ic_home(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx + s, cy), (cx + s * .72, cy), (cx + s * .72, cy + s),
               (cx - s * .72, cy + s), (cx - s * .72, cy), (cx - s, cy)], fill=WHITE)
    d.rectangle((cx - s * .22, cy + s * .25, cx + s * .22, cy + s), fill=(140, 50, 235, 255))


def ic_retry(d, cx, cy, s):
    bb = (cx - s, cy - s, cx + s, cy + s)
    d.arc(bb, 40, 330, fill=WHITE, width=int(s * .28))
    a = math.radians(40)
    tx, ty = cx + s * math.cos(a), cy - s * math.sin(a)
    d.polygon([(tx + s * .45, ty - s * .05), (tx - s * .15, ty - s * .55), (tx - s * .2, ty + s * .5)], fill=WHITE)


def ic_arrow(d, cx, cy, s, direction=1):
    d.line((cx - s * direction, cy, cx + s * .7 * direction, cy), fill=WHITE, width=int(s * .35))
    d.polygon([(cx + s * direction, cy), (cx + s * .1 * direction, cy - s * .8), (cx + s * .1 * direction, cy + s * .8)], fill=WHITE)


def ic_gear(d, cx, cy, s):
    d.ellipse((cx - s * .7, cy - s * .7, cx + s * .7, cy + s * .7), fill=WHITE)
    for k in range(8):
        a = math.radians(k * 45)
        px, py = cx + s * math.cos(a), cy + s * math.sin(a)
        d.ellipse((px - s * .22, py - s * .22, px + s * .22, py + s * .22), fill=WHITE)
    d.ellipse((cx - s * .3, cy - s * .3, cx + s * .3, cy + s * .3), fill=PANEL)


def ic_bars(d, cx, cy, s):
    for i, h in enumerate((.55, 1.0, .75)):
        x = cx + (i - 1) * s * .75
        d.rounded_rectangle((x - s * .22, cy + s - 2 * s * h, x + s * .22, cy + s), radius=int(s * .1), fill=WHITE)


def ic_note(d, cx, cy, s):
    d.ellipse((cx - s * .75, cy + s * .25, cx - s * .05, cy + s * .85), fill=WHITE)
    d.rectangle((cx - s * .15, cy - s * .8, cx + s * .05, cy + s * .55), fill=WHITE)
    d.polygon([(cx + s * .05, cy - s * .8), (cx + s * .8, cy - s * .55), (cx + s * .8, cy - s * .15), (cx + s * .05, cy - s * .4)], fill=WHITE)


def ic_speaker(d, cx, cy, s):
    d.polygon([(cx - s, cy - s * .35), (cx - s * .5, cy - s * .35), (cx, cy - s * .85), (cx, cy + s * .85),
               (cx - s * .5, cy + s * .35), (cx - s, cy + s * .35)], fill=WHITE)
    for r in (.6, 1.0):
        d.arc((cx - s * r + s * .3, cy - s * r, cx + s * r + s * .3, cy + s * r), -45, 45, fill=WHITE, width=int(s * .2))


def ic_help(d, cx, cy, s):
    d.ellipse((cx - s, cy - s, cx + s, cy + s), outline=WHITE, width=int(s * .16))
    f = ImageFont.truetype(FONT, int(s * 1.5))
    d.text((cx, cy + s * .05), "?", font=f, fill=WHITE, anchor="mm")


def ic_pause(d, cx, cy, s):
    for dx in (-.42, .42):
        d.rounded_rectangle((cx + s * dx - s * .2, cy - s * .8, cx + s * dx + s * .2, cy + s * .8), radius=int(s * .1), fill=WHITE)


def ic_close(d, cx, cy, s):
    k = s * .72
    d.line((cx - k, cy - k, cx + k, cy + k), fill=WHITE, width=int(s * .36))
    d.line((cx - k, cy + k, cx + k, cy - k), fill=WHITE, width=int(s * .36))


def ic_play(d, cx, cy, s):
    d.polygon([(cx - s * .6, cy - s * .85), (cx - s * .6, cy + s * .85), (cx + s * .9, cy)], fill=WHITE)


def ic_star(d, cx, cy, s):
    pts = []
    for k in range(10):
        r = s if k % 2 == 0 else s * .45
        a = math.radians(-90 + k * 36)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    d.polygon(pts, fill=(255, 205, 50, 255))


# ---------- العناصر ----------
def pill(name, text, color, icon=None, w=440, h=112, icon_right=False):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    light = tuple(min(255, c + 55) for c in color[:3]) + (255,)
    dark = tuple(max(0, c - 40) for c in color[:3]) + (255,)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=H // 2, fill=dark)
    d.rounded_rectangle((0, 0, W - 1, int(H * .93)), radius=H // 2, fill=color)
    d.rounded_rectangle((6 * SS, 6 * SS, W - 6 * SS, H - 8 * SS), radius=H // 2, outline=light, width=3 * SS)
    f = font(int(h * .42))
    tw = d.textlength(text, font=f)
    isz = h * SS * .26
    gap = 18 * SS
    total = tw + (isz * 2 + gap if icon else 0)
    x = (W - total) / 2
    cy = H * .48
    if icon:
        icon(d, x + isz, cy, isz)
        x += isz * 2 + gap
    d.text((x, cy), text, font=f, fill=WHITE, anchor="lm")
    finish(im, name)


def round_btn(name, icon, d_=116):
    im = canvas(d_, d_)
    d = ImageDraw.Draw(im)
    c = d_ * SS / 2
    r = d_ * SS * .38
    gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(gl).ellipse((c - r - 4 * SS, c - r - 4 * SS, c + r + 4 * SS, c + r + 4 * SS), fill=PURPLE_B)
    gl = gl.filter(ImageFilter.GaussianBlur(5 * SS))
    gl.putalpha(gl.getchannel("A").point(lambda v: int(v * .6)))
    im = Image.alpha_composite(im, gl)
    d = ImageDraw.Draw(im)
    d.ellipse((c - r, c - r, c + r, c + r), fill=PANEL, outline=PURPLE_B, width=3 * SS)
    icon(d, c, c, r * .48)
    finish(im, name)


def toggle(name, on):
    w, h = 150, 76
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    col = (96, 214, 40, 255) if on else (92, 88, 130, 255)
    if on:
        gl = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).rounded_rectangle((4 * SS, 4 * SS, W - 4 * SS, H - 4 * SS), radius=H // 2, fill=(120, 255, 60, 255))
        gl = gl.filter(ImageFilter.GaussianBlur(5 * SS))
        im = Image.alpha_composite(im, gl)
        d = ImageDraw.Draw(im)
    d.rounded_rectangle((6 * SS, 6 * SS, W - 6 * SS, H - 6 * SS), radius=H // 2, fill=col)
    f = font(26)
    kx = W - 6 * SS - (H - 12 * SS) / 2 if on else 6 * SS + (H - 12 * SS) / 2
    d.text((W * .32 if on else W * .66, H / 2), "ON" if on else "OFF", font=f, fill=WHITE, anchor="mm")
    kr = (H - 20 * SS) / 2
    d.ellipse((kx - kr, H / 2 - kr, kx + kr, H / 2 + kr), fill=WHITE)
    finish(im, name)


def options_panel(name="options_panel.png", w=390, h=560):
    im = canvas(w, h)
    d = ImageDraw.Draw(im)
    W, H = w * SS, h * SS
    top = 34 * SS
    d.rounded_rectangle((8 * SS, top, W - 8 * SS, H - 8 * SS), radius=34 * SS, fill=(8, 8, 36, 245))
    d.rounded_rectangle((8 * SS, top, W - 8 * SS, H - 8 * SS), radius=34 * SS, outline=(120, 90, 240, 255), width=4 * SS)
    # ترويسة Options
    d.rounded_rectangle((w * SS * .2, 10 * SS, W * .8, 78 * SS), radius=34 * SS, fill=(30, 20, 80, 255),
                        outline=(120, 90, 240, 255), width=3 * SS)
    ic_gear(d, W * .3, 44 * SS, 17 * SS)
    d.text((W * .4, 44 * SS), "Options", font=font(28), fill=WHITE, anchor="lm")
    for (sx, sy) in ((60, 120), (330, 140), (320, 420), (70, 400), (190, 500)):
        d.polygon([(sx * SS, (sy - 7) * SS), ((sx + 2) * SS, (sy - 2) * SS), ((sx + 7) * SS, sy * SS),
                   ((sx + 2) * SS, (sy + 2) * SS), (sx * SS, (sy + 7) * SS), ((sx - 2) * SS, (sy + 2) * SS),
                   ((sx - 7) * SS, sy * SS), ((sx - 2) * SS, (sy - 2) * SS)], fill=(150, 120, 255, 200))
    finish(im, name)


def play_big():
    ring = Image.open(os.path.join(IMG, "ring.png")).convert("RGBA")
    size = 380
    ring = ring.resize((size, size), Image.LANCZOS)
    big = ring.resize((size * 2, size * 2), Image.LANCZOS)
    d = ImageDraw.Draw(big)
    c = size
    s = size * .2
    tri = [(c - s * .7, c - s * 1.05), (c - s * .7, c + s * 1.05), (c + s * 1.15, c)]
    d.polygon(tri, fill=WHITE)
    big.resize((size, size), Image.LANCZOS).save(os.path.join(IMG, "btn_play.png"))
    print("saved btn_play.png")


def game_over_png():
    src = os.environ.get("GAMEOVER_SRC")
    if not src or not os.path.exists(src):
        print("skip game_over (no GAMEOVER_SRC)")
        return
    import numpy as np
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.float32)
    m = a.max(axis=2)
    al = np.clip((m - 52) / 55, 0, 1)
    h, w = al.shape
    yy, xx = np.mgrid[0:h, 0:w]
    corner = (xx / 300.0 + yy / 300.0) < 1.15      # الزاوية الصفراء أعلى اليسار
    al[corner] = 0
    out = Image.fromarray(np.dstack([a, al * 255]).astype(np.uint8), "RGBA")
    bb = out.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox()
    out = out.crop(bb)
    out.thumbnail((700, 700), Image.LANCZOS)
    out.save(os.path.join(IMG, "game_over.png"))
    print("saved game_over.png", out.size)


ONLY = set(sys.argv[1:])      # لو كتبت أسماء ملفات بعد الأمر يولّد هي فقط


def want(name):
    return not ONLY or name in ONLY


def main():
    if want("btn_play_again.png"):
        pill("btn_play_again.png", "Play Again", (240, 30, 150, 255), ic_retry)
    if want("btn_home.png"):
        pill("btn_home.png", "Home", (115, 48, 205, 255), ic_home)
    if want("btn_next.png"):
        pill("btn_next.png", "Next Level", (115, 48, 205, 255), None)
    if want("btn_back.png"):
        pill("btn_back.png", "Back", (130, 55, 225, 255), lambda d, cx, cy, s: ic_arrow(d, cx, cy, s, -1))
    if want("icon_settings.png"):
        round_btn("icon_settings.png", ic_gear)
    if want("icon_stats.png"):
        round_btn("icon_stats.png", ic_bars)
    if want("icon_star_btn.png"):
        round_btn("icon_star_btn.png", ic_star)
    if want("icon_back.png"):
        round_btn("icon_back.png", lambda d, cx, cy, s: ic_arrow(d, cx, cy, s, -1))
    if want("icon_music.png"):
        round_btn("icon_music.png", ic_note)
    if want("icon_sound.png"):
        round_btn("icon_sound.png", ic_speaker)
    if want("icon_help.png"):
        round_btn("icon_help.png", ic_help)
    if want("icon_pause_btn.png"):
        round_btn("icon_pause_btn.png", ic_pause)
    if want("icon_play_btn.png"):
        round_btn("icon_play_btn.png", ic_play)
    if want("icon_home_btn.png"):
        round_btn("icon_home_btn.png", ic_home)
    if want("icon_exit_btn.png"):
        round_btn("icon_exit_btn.png", ic_close)
    if want("toggle_on.png"):
        toggle("toggle_on.png", True)
    if want("toggle_off.png"):
        toggle("toggle_off.png", False)
    if want("options_panel.png"):
        options_panel()
    if want("btn_play.png"):
        play_big()
    if want("game_over.png"):
        game_over_png()


if __name__ == "__main__":
    main()
