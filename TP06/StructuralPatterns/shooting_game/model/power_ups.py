"""Power-ups: bonuses that belong to no world (they stay when the level changes).

- Star, SpeedBoots, Sword: picking one up wraps the wizard's powers in one more
  decorator (model/powers.py) for one minute. A new ability = a new decorator.
- Mirror: copies of the wizard appear for one minute (Composite, model/team.py).
"""
from model.rewards import Reward
from model.powers import Invincible, Fast, Strong


class PowerUp(Reward):
    """A bonus lying on the board for a few seconds."""
    POWER = None              # ability (decorator) given to the wizard for one minute
    COPIES = 0                # copies of the wizard that appear for one minute
    LIFETIME = 12.0
    SIZE = (48, 48)

    def apply(self, player):
        if self.POWER is not None:
            player.gain(self.POWER)


class Star(PowerUp):
    """Invincible for one minute."""
    KIND = "star"
    POWER = Invincible


class SpeedBoots(PowerUp):
    """Faster for one minute."""
    KIND = "boots"
    POWER = Fast


class Sword(PowerUp):
    """Double damage for one minute."""
    KIND = "sword"
    POWER = Strong


class Mirror(PowerUp):
    """Two copies of the wizard for one minute (the game makes them)."""
    KIND = "mirror"
    COPIES = 2


POWER_UPS = [Mirror, Star, SpeedBoots, Sword]      # the order in which they drop
