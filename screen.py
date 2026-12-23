"""الكلاس الأب لكل الشاشات."""


class Screen:
    music_key = "menu"      # مفتاح الموسيقى من settings.MUSIC

    def __init__(self, game):
        self.game = game
        self.res = game.res
        self.sound = game.sound

    def handle_event(self, event):
        pass

    def update(self, dt):
        pass

    def draw(self, surface):
        pass
