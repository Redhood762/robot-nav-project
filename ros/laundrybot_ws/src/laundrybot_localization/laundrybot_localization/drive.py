import math
from dataclasses import dataclass


@dataclass(frozen=True)
class WheelGeometry:
    diameter: float = 0.105
    base: float = 0.31
    ticks_per_revolution: int = 360

    def __post_init__(self):
        if min(self.diameter, self.base, self.ticks_per_revolution) <= 0:
            raise ValueError("Wheel dimensions and encoder resolution must be positive")

    @property
    def meters_per_tick(self):
        return math.pi * self.diameter / self.ticks_per_revolution

    @classmethod
    def from_node(cls, node):
        defaults = cls()
        return cls(node.declare_parameter("wheel_diameter", defaults.diameter).value,
                   node.declare_parameter("wheel_base", defaults.base).value,
                   node.declare_parameter("ticks_per_revolution", defaults.ticks_per_revolution).value)


class EncoderModel:
    def __init__(self, wheels):
        self.wheels = wheels
        self.left = self.right = 0.0

    def advance(self, linear, angular, dt):
        half_turn = angular * self.wheels.base / 2
        self.left += (linear - half_turn) * dt / self.wheels.meters_per_tick
        self.right += (linear + half_turn) * dt / self.wheels.meters_per_tick
        return round(self.left), round(self.right)


def wrap(angle):
    return math.atan2(math.sin(angle), math.cos(angle))


class WheelOdometry:
    def __init__(self, wheels):
        self.wheels = wheels
        self.previous = None
        self.x = self.y = self.theta = 0.0

    def update(self, left, right, imu_yaw=None):
        previous = self.previous
        self.previous = (left, right)
        if previous is None:
            return 0.0, 0.0
        dl = (left - previous[0]) * self.wheels.meters_per_tick
        dr = (right - previous[1]) * self.wheels.meters_per_tick
        distance = (dl + dr) / 2
        angle = (dr - dl) / self.wheels.base if imu_yaw is None else wrap(imu_yaw - self.theta)
        midpoint = self.theta + angle / 2
        self.x += distance * math.cos(midpoint)
        self.y += distance * math.sin(midpoint)
        self.theta = wrap(self.theta + angle)
        return distance, angle
