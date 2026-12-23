"""نقطة تشغيل اللعبة: python main.py"""
import os
from game import Game


def ensure_sounds():
    """إذا ملفات الصوت غير موجودة نولّدها تلقائيًا."""
    from settings import SND_DIR
    if not os.path.exists(os.path.join(SND_DIR, "jump.wav")):
        import generate_sounds
        generate_sounds.main()


if __name__ == "__main__":
    ensure_sounds()
    Game().run()
