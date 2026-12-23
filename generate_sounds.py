"""يولّد أصوات ناعمة (wav) بالكود. شغّله: python generate_sounds.py
لو تبي أصوات حقيقية: حط ملفات بنفس الأسماء في assets/sounds (wav أو ogg أو mp3) وهي تتقدم على هذي."""
import os
import wave
import numpy as np

RATE = 44100
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "sounds")
rng = np.random.default_rng(1)


def t_axis(dur):
    return np.linspace(0, dur, int(RATE * dur), endpoint=False)


def lowpass(x, k):
    """فلتر بسيط يخفف الحدة (متوسط متحرك)."""
    return np.convolve(x, np.ones(k) / k, mode="same")


def fade(x, a=0.004, r=0.02):
    n_a, n_r = int(RATE * a), int(RATE * r)
    x = x.copy()
    x[:n_a] *= np.linspace(0, 1, n_a)
    x[-n_r:] *= np.linspace(1, 0, n_r)
    return x


def bell(freq, dur, vol=0.5, decay=7.0):
    """نغمة جرس/ماريمبا: أساسي + هارمونيات تخف بسرعة."""
    t = t_axis(dur)
    w = (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2.0 * t) * np.exp(-12 * t)
         + 0.15 * np.sin(2 * np.pi * freq * 3.0 * t) * np.exp(-18 * t))
    return fade(w * np.exp(-decay * t) * vol)


def glide(f0, f1, dur, vol=0.5, decay=6.0):
    t = t_axis(dur)
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / RATE
    return fade(np.sin(ph) * np.exp(-decay * t) * vol)


def place(parts, starts, total):
    out = np.zeros(int(RATE * total))
    for p, s in zip(parts, starts):
        i = int(RATE * s)
        out[i:i + len(p)] += p[: len(out) - i]
    return out


def save(name, data):
    data = data / max(1.0, np.abs(data).max() / 0.9)
    pcm = (data * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        f.writeframes(pcm.tobytes())
    print("saved", name)


def make_music():
    bpm = 96
    beat = 60 / bpm
    prog = [(261.63, 329.63, 392.0), (220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66)]
    total = beat * 4 * len(prog)
    parts, starts = [], []
    for bi, ch in enumerate(prog):
        t0 = bi * beat * 4
        for i in range(8):
            note = ch[[0, 1, 2, 1, 0, 1, 2, 1][i]] * 2
            parts.append(bell(note, beat * 1.2, 0.16, 5))
            starts.append(t0 + i * beat / 2)
        parts.append(bell(ch[0] / 2, beat * 3.5, 0.3, 1.4))      # باس هادي
        starts.append(t0)
    return place(parts, starts, total)


def main():
    os.makedirs(OUT, exist_ok=True)
    # قفزة: فقاعة ناعمة
    save("jump", glide(330, 700, 0.13, 0.6, 9))
    # نجمة: نغمتين جرس عاليتين
    save("star", place([bell(1318.5, 0.5, 0.45, 6), bell(1760, 0.6, 0.45, 5)], [0, 0.09], 0.7))
    # تغيير اللون: وووش خفيف صاعد
    sw = lowpass(rng.uniform(-1, 1, int(RATE * 0.22)), 40) * np.exp(-9 * t_axis(0.22)) * 3
    save("switch", fade(sw * 0.35 + glide(500, 1100, 0.22, 0.35, 8)))
    # خسارة: ضربة منخفضة + نزول نغمة
    th = lowpass(rng.uniform(-1, 1, int(RATE * 0.3)), 60) * np.exp(-12 * t_axis(0.3)) * 4
    save("hit", fade(glide(220, 60, 0.4, 0.8, 5)[: int(RATE * 0.4)] + np.pad(th * 0.5, (0, int(RATE * 0.1)))))
    # فوز: ارتجال صاعد
    notes = [523.25, 659.25, 783.99, 1046.5, 1318.5]
    save("win", place([bell(f, 0.9, 0.45, 3.5) for f in notes], [i * 0.13 for i in range(5)], 1.6))
    # ضغطة زر: نقرة ناعمة
    save("click", glide(900, 520, 0.06, 0.5, 20))
    # كريستالة الزمن: لمعة صاعدة
    save("power", place([bell(f, 0.7, 0.4, 4) for f in (659.25, 880, 1174.7, 1568)], [0, 0.07, 0.14, 0.21], 1.0)
         + 0.0)


if __name__ == "__main__":
    main()
