"""يولّد خلفيات الشاشات: bg_levels.jpg و bg_win.jpg و bg_lose.jpg داخل assets/images.
شغّله: python make_backgrounds.py  (أو بدّل الصور بصورك بنفس الأسماء)."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

IMG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "images")
W, H = 900, 1600
rng = np.random.default_rng(7)


def grad(top, bottom):
    t = np.linspace(0, 1, H)[:, None, None]
    return (np.array(top) * (1 - t) + np.array(bottom) * t) * np.ones((H, W, 3))


def radial(cx, cy, r, color, strength=1.0):
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt((x - cx * W) ** 2 + (y - cy * H) ** 2) / (r * W)
    a = np.clip(1 - d, 0, 1) ** 2 * strength
    return a[..., None] * np.array(color)


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype("uint8"))


def sparkles(im, n, colors, size=(3, 9)):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for _ in range(n):
        x, y = rng.integers(0, W), rng.integers(0, H)
        r = int(rng.integers(*size))
        c = colors[int(rng.integers(len(colors)))]
        d.line((x - r, y, x + r, y), fill=(*c, 230), width=2)
        d.line((x, y - r, x, y + r), fill=(*c, 230), width=2)
        d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(255, 255, 255, 255))
    glow = layer.filter(ImageFilter.GaussianBlur(5))
    out = im.convert("RGBA")
    out = Image.alpha_composite(out, glow)
    return Image.alpha_composite(out, layer).convert("RGB")


def rings(im, cx, cy, radii, color, width=14, alpha=70):
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for r in radii:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(*color, alpha), width=width)
    layer = layer.filter(ImageFilter.GaussianBlur(2))
    return Image.alpha_composite(im.convert("RGBA"), layer).convert("RGB")


def vignette(arr, amount=0.45):
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
    return arr * (1 - amount * np.clip(d - 0.4, 0, 1))[..., None]


def levels():
    a = grad((8, 14, 52), (6, 52, 92))
    a += radial(0.15, 0.12, 0.7, (30, 200, 240), 0.55) + radial(0.9, 0.85, 0.8, (120, 60, 235), 0.6)
    a += radial(0.5, 0.5, 0.9, (20, 90, 160), 0.25)
    im = to_img(vignette(a, 0.35))
    im = rings(im, int(W * 0.95), int(H * 0.08), [180, 280, 380, 480], (23, 212, 245), 16, 80)
    im = rings(im, int(W * 0.02), int(H * 0.95), [200, 320, 440], (147, 51, 234), 18, 80)
    im = sparkles(im, 40, [(23, 212, 245), (255, 255, 255), (255, 197, 40)])
    im.save(os.path.join(IMG, "bg_levels.jpg"), quality=90)


def win():
    a = grad((50, 12, 90), (170, 30, 120))
    a += radial(0.5, 0.3, 0.9, (255, 200, 60), 0.85) + radial(0.5, 0.3, 0.35, (255, 245, 200), 0.8)
    a += radial(0.1, 0.95, 0.7, (255, 90, 170), 0.5) + radial(0.95, 0.95, 0.7, (80, 120, 255), 0.5)
    im = to_img(vignette(a, 0.3))
    # أشعة احتفال
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = W // 2, int(H * 0.3)
    for k in range(18):
        ang = np.radians(k * 20)
        a1, a2 = ang - 0.07, ang + 0.07
        pts = [(cx, cy), (cx + 1800 * np.cos(a1), cy + 1800 * np.sin(a1)), (cx + 1800 * np.cos(a2), cy + 1800 * np.sin(a2))]
        d.polygon(pts, fill=(255, 230, 150, 38))
    im = Image.alpha_composite(im.convert("RGBA"), layer.filter(ImageFilter.GaussianBlur(6))).convert("RGB")
    # قصاصات ملونة
    conf = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(conf)
    cols = [(23, 212, 245), (240, 24, 154), (255, 197, 40), (147, 51, 234), (255, 255, 255)]
    for _ in range(140):
        x, y = int(rng.integers(0, W)), int(rng.integers(0, H))
        w, h = int(rng.integers(8, 22)), int(rng.integers(14, 34))
        c = cols[int(rng.integers(len(cols)))]
        piece = Image.new("RGBA", (w, h), (*c, 235))
        piece = piece.rotate(float(rng.integers(0, 180)), expand=True)
        conf.alpha_composite(piece, (x, y))
    im = Image.alpha_composite(im.convert("RGBA"), conf).convert("RGB")
    im = sparkles(im, 45, [(255, 240, 160), (255, 255, 255)], (4, 12))
    im.save(os.path.join(IMG, "bg_win.jpg"), quality=90)


def lose():
    a = grad((22, 6, 30), (70, 8, 40))
    a += radial(0.5, 0.95, 0.9, (255, 60, 70), 0.55) + radial(0.1, 0.1, 0.7, (80, 40, 170), 0.45)
    a += radial(0.9, 0.35, 0.5, (140, 20, 90), 0.4)
    im = to_img(vignette(a, 0.6))
    im = rings(im, int(W * 0.5), int(H * 1.0), [260, 420, 580, 740], (255, 70, 90), 14, 60)
    # جمرات صاعدة
    ember = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ember)
    for _ in range(90):
        x = int(rng.integers(0, W))
        y = int(H * (1 - rng.random() ** 1.6))
        r = int(rng.integers(2, 7))
        c = [(255, 90, 80), (255, 150, 60), (200, 60, 160)][int(rng.integers(3))]
        d.ellipse((x - r, y - r, x + r, y + r), fill=(*c, int(rng.integers(120, 240))))
    glow = ember.filter(ImageFilter.GaussianBlur(6))
    im = Image.alpha_composite(Image.alpha_composite(im.convert("RGBA"), glow), ember).convert("RGB")
    # تشققات خفيفة
    cr = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(cr)
    for _ in range(7):
        x, y = int(rng.integers(100, W - 100)), int(H * 0.95)
        for _s in range(14):
            nx, ny = x + int(rng.integers(-60, 60)), y - int(rng.integers(30, 90))
            d.line((x, y, nx, ny), fill=(255, 90, 100, 90), width=2)
            x, y = nx, ny
    im = Image.alpha_composite(im.convert("RGBA"), cr.filter(ImageFilter.GaussianBlur(1.2))).convert("RGB")
    im.save(os.path.join(IMG, "bg_lose.jpg"), quality=90)


if __name__ == "__main__":
    levels(); win(); lose()
    print("done")
