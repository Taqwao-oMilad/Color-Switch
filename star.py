"""النجمة اللي تتجمع داخل المستوى."""
import math


class Star:
    SIZE = 38

    def __init__(self, x, y, image):
        self.x = x
        self.y = y
        self.image = image
        self.collected = False
        self.t = 0.0

    def update(self, dt):
        self.t += dt

    def draw(self, screen, cam_y):
        if self.collected:
            return
        bob = math.sin(self.t * 3) * 4        # حركة طفو بسيطة
        rect = self.image.get_rect(center=(self.x, self.y + bob - cam_y))
        screen.blit(self.image, rect)

    def try_collect(self, ball):
        if self.collected:
            return False
        if math.hypot(ball.x - self.x, ball.y - self.y) < self.SIZE / 2 + ball.radius:
            self.collected = True
            return True
        return False
