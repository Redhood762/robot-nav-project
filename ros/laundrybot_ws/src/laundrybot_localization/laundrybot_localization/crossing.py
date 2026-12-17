import math


class SimulatedCrossing:
    """One three-second blockage after two metres of travel."""

    def __init__(self):
        self.previous = None
        self.distance = 0.0
        self.started = None

    def blocked(self, x, y, seconds):
        if self.previous is not None:
            self.distance += math.hypot(x - self.previous[0], y - self.previous[1])
        self.previous = (x, y)
        if self.started is None and self.distance >= 2.0:
            self.started = seconds
        return self.started is not None and seconds - self.started < 3.0
