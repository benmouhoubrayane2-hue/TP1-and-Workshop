"""The wizard's powers, changed at run time by decorators (Decorator pattern).

    Component           : Powers         - what the game asks about the wizard's powers:
                          damage_taken(), speed(), shot_damage(), update(), active().
    Concrete component  : NormalPowers   - the wizard without any bonus.
    Decorator           : PowerDecorator - wraps another Powers object, forwards every
                          question to it, and only lasts DURATION seconds (one minute).
    Concrete decorators : Invincible, Fast, Strong - each one changes ONE answer.

Decorators wrap each other, so the abilities add up: Fast(Invincible(NormalPowers()))
is invincible AND fast, and each one ends on its own. Adding a new ability means writing
one new decorator: the wizard, the other abilities and the game rules do not change.
"""
from abc import ABC, abstractmethod

ABILITY_TIME = 60.0          # seconds: a power-up lasts one minute


class Powers(ABC):
    """Component: the wizard's powers."""

    @abstractmethod
    def damage_taken(self, amount):
        """Damage really taken when an attack does `amount`."""

    @abstractmethod
    def speed(self, base):
        """Speed of the wizard (pixels per second) from his normal speed."""

    @abstractmethod
    def shot_damage(self, base):
        """Damage of a projectile from the weapon's normal damage."""

    def update(self, dt):
        """Let `dt` seconds pass; return the powers still active."""
        return self

    def active(self):
        """[(name, seconds left)] of the abilities in use, oldest first."""
        return []

    def find(self, power_class):
        """The active ability of this class, or None."""
        return None


class NormalPowers(Powers):
    """Concrete component: no bonus at all."""

    def damage_taken(self, amount):
        return amount

    def speed(self, base):
        return base

    def shot_damage(self, base):
        return base


class PowerDecorator(Powers):
    """Decorator: a temporary ability wrapped around other powers.
    By default it forwards every question to the powers it wraps."""
    NAME = "Power"
    DURATION = ABILITY_TIME

    def __init__(self, inner):
        self.inner = inner                   # the powers it decorates
        self.time_left = self.DURATION

    def damage_taken(self, amount):
        return self.inner.damage_taken(amount)

    def speed(self, base):
        return self.inner.speed(base)

    def shot_damage(self, base):
        return self.inner.shot_damage(base)

    def update(self, dt):
        """When its time is over, the decorator removes itself: the powers it
        wrapped are returned instead of it."""
        self.inner = self.inner.update(dt)
        self.time_left -= dt
        return self if self.time_left > 0 else self.inner

    def active(self):
        return self.inner.active() + [(self.NAME, self.time_left)]

    def find(self, power_class):
        return self if isinstance(self, power_class) else self.inner.find(power_class)

    def renew(self):
        """The same power-up again: one more full minute."""
        self.time_left = self.DURATION


class Invincible(PowerDecorator):
    """Nothing can hurt the wizard."""
    NAME = "Invincible"

    def damage_taken(self, amount):
        return 0


class Fast(PowerDecorator):
    """The wizard runs faster."""
    NAME = "Fast"
    FACTOR = 1.5

    def speed(self, base):
        return self.inner.speed(base) * self.FACTOR


class Strong(PowerDecorator):
    """The wizard's projectiles do double damage."""
    NAME = "Strong"
    FACTOR = 2

    def shot_damage(self, base):
        return self.inner.shot_damage(base) * self.FACTOR
