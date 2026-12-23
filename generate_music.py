"""يولّد 4 مقاطع موسيقى مؤقتة داخل assets/music: menu, level_1, level_2, level_3.
شغّله: python generate_music.py   (بعدها بدّلها بأغانيك بنفس الأسماء أو غيّر الأسماء في settings.MUSIC)."""
import os
import wave
import numpy as np
from generate_sounds import RATE, bell, place, lowpass, fade, t_axis, rng

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "music")
N = {"C": 261.63, "D": 293.66, "E": 329.63, "F": 349.23, "G": 392.0, "A": 440.0, "B": 493.88}


def f(name, octave=0):
    base = N[name[0]] * (2 ** octave)
    return base * (2 ** (1 / 12)) if name.endswith("#") else base


def pluck(freq, dur, vol, decay=9):
    t = t_axis(dur)
    w = np.sin(2 * np.pi * freq * t) + 0.5 * np.sin(4 * np.pi * freq * t) * np.exp(-8 * t)
    return fade(w * np.exp(-decay * t) * vol)


def bass(freq, dur, vol, decay=4):
    t = t_axis(dur)
    return fade(np.tanh(2.2 * np.sin(2 * np.pi * freq * t)) * np.exp(-decay * t) * vol)


def kick(vol=0.8):
    t = t_axis(0.25)
    fr = 140 * np.exp(-18 * t) + 45
    return fade(np.sin(2 * np.pi * np.cumsum(fr) / RATE) * np.exp(-9 * t) * vol)


def hat(vol=0.18):
    n = rng.uniform(-1, 1, int(RATE * 0.05))
    return fade(n - lowpass(n, 6), 0.001, 0.01) * np.exp(-60 * t_axis(0.05)) * vol * 3


def snare(vol=0.4):
    n = rng.uniform(-1, 1, int(RATE * 0.18))
    return fade(n * np.exp(-24 * t_axis(0.18)) * vol)


def pad(freqs, dur, vol):
    t = t_axis(dur)
    w = sum(np.sin(2 * np.pi * fr * t) + 0.4 * np.sin(2 * np.pi * fr * 2.01 * t) for fr in freqs)
    env = np.minimum(1, t / 0.4) * np.minimum(1, (dur - t) / 0.4)
    return w * env * vol / len(freqs)


def build(bpm, prog, arp_pat, arp_oct, bass_pat, drums, lead=None, pad_vol=0.12, arp_vol=0.16, bass_vol=0.32):
    beat = 60 / bpm
    bar = beat * 4
    total = bar * len(prog)
    parts, starts = [], []

    def add(p, s):
        parts.append(p)
        starts.append(s)

    for bi, (root, chord) in enumerate(prog):
        t0 = bi * bar
        add(pad(chord, bar + 0.2, pad_vol), t0)
        steps = len(arp_pat)
        for i, idx in enumerate(arp_pat):
            if idx is None:
                continue
            add(pluck(chord[idx % 3] * arp_oct, beat * 0.8, arp_vol), t0 + i * bar / steps)
        for i, on in enumerate(bass_pat):
            if on:
                add(bass(root, beat * 0.9, bass_vol), t0 + i * bar / len(bass_pat))
        for kind, pat in drums.items():
            for i, on in enumerate(pat):
                if on:
                    add({"kick": kick, "hat": hat, "snare": snare}[kind](), t0 + i * bar / len(pat))
        if lead:
            for i, fr in enumerate(lead[bi % len(lead)]):
                if fr:
                    add(bell(fr, beat * 1.4, 0.22, 3.5), t0 + i * beat)
    return place(parts, starts, total)


def tracks():
    C, Am, F, G = (f("C"), (f("C"), f("E"), f("G"))), (f("A", -1), (f("A"), f("C", 1), f("E", 1))), \
        (f("F", -1), (f("F"), f("A"), f("C", 1))), (f("G", -1), (f("G"), f("B"), f("D", 1)))
    Dm, Bb, Gm = (f("D", -1), (f("D"), f("F"), f("A"))), (f("A#", -1), (f("A#"), f("D", 1), f("F", 1))), \
        (f("G", -1), (f("G"), f("A#"), f("D", 1)))
    Em, Cc = (f("E", -1), (f("E"), f("G"), f("B"))), (f("C", -1), (f("C"), f("E"), f("G")))
    # القائمة: هادية وحالمة
    menu = build(80, [C, Am, F, G, C, Am, F, G], [0, 1, 2, 1, 0, 1, 2, 1], 2, [1, 0, 0, 0],
                 {}, lead=[[f("E", 1), 0, f("G", 1), 0], [f("A", 1), 0, f("G", 1), 0],
                           [f("F", 1), 0, f("A", 1), 0], [f("D", 1), 0, f("B"), 0]], pad_vol=0.2, arp_vol=0.14)
    # المستوى 1: مرح وخفيف
    l1 = build(108, [C, G, Am, F, C, G, F, G], [0, 1, 2, 1, 2, 1, 0, 1], 2, [1, 0, 1, 0],
               {"hat": [0, 0, 1, 0, 0, 0, 1, 0], "kick": [1, 0, 0, 0, 0, 0, 0, 0]},
               lead=[[f("G", 1), f("E", 1), f("G", 1), f("A", 1)], [f("B", 1), f("G", 1), f("D", 1), f("G", 1)]])
    # المستوى 2: أسرع وإيقاع ثابت
    l2 = build(126, [Am, F, C, G, Am, F, G, Em], [0, 2, 1, 2, 0, 2, 1, 2], 2, [1, 0, 1, 1],
               {"kick": [1, 0, 0, 0, 1, 0, 0, 0], "hat": [0, 1] * 4, "snare": [0, 0, 0, 0, 1, 0, 0, 0]},
               lead=[[f("A", 1), f("C", 2), f("B", 1), f("A", 1)], [f("F", 1), f("A", 1), f("G", 1), f("E", 1)]], arp_vol=0.17)
    # المستوى 3: داكن ومتوتر
    l3 = build(144, [Dm, Bb, Gm, Am, Dm, Bb, Gm, Am], [0, 1, 2, 1, 2, 1, 0, 2, 0, 1, 2, 1, 2, 1, 0, 2], 2,
               [1, 1, 0, 1, 1, 0, 1, 0],
               {"kick": [1, 0, 0, 0, 1, 0, 0, 1], "hat": [1, 1] * 8, "snare": [0, 0, 0, 0, 1, 0, 0, 0]},
               lead=[[f("D", 2), 0, f("F", 2), f("E", 2)], [f("D", 2), f("C", 2), f("A#", 1), 0]], arp_vol=0.18, bass_vol=0.4)
    return {"menu": menu, "level_1": l1, "level_2": l2, "level_3": l3}


def save(name, data):
    data = data / max(1.0, np.abs(data).max() / 0.85)
    data = data[::2] if False else (data[: len(data) // 2 * 2].reshape(-1, 2).mean(axis=1))   # 44100 -> 22050
    pcm = (data * 32767).astype(np.int16)
    with wave.open(os.path.join(OUT, name + ".wav"), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE // 2)
        w.writeframes(pcm.tobytes())
    print("saved", name, round(len(pcm) / (RATE // 2), 1), "sec")


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for k, v in tracks().items():
        save(k, v)
