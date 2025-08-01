class Seed:
    def __init__(self, x, y, growth_time=5):
        self.x = x
        self.y = y
        self.wheat = False
        self.growth_time = growth_time
        self.current_growth = 0

    def grow(self):
        if self.current_growth < self.growth_time:
            self.current_growth += 1
        if self.current_growth == self.growth_time:
            self.wheat = True
        return self.wheat