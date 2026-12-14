"""Controllable: what the game needs from a character driven by a human player.

It is used by two structural patterns:
- Adapter  : the wizard (Player) implements it directly; MonsterPlayer
             (model/monster_player.py) adapts any existing Monster to it.
- Composite: it is the COMPONENT. A single character is a leaf; PlayerGroup
             (model/team.py) holds several of them and is driven exactly like one.

Every Controllable also has a `trigger_pressed` attribute (the fire key is held).
"""
from abc import ABC, abstractmethod


class Controllable(ABC):

    @abstractmethod
    def steer(self, direction):
        """Direction asked by the keyboard: (x, y) with x and y in -1, 0, 1."""

    @abstractmethod
    def pull_trigger(self, pressed):
        """The fire key is held (True) or released (False)."""

    @abstractmethod
    def attack(self):
        """Use the fire key now: return the list of new projectiles (empty if none)."""

    @abstractmethod
    def update(self, dt):
        """Move for `dt` seconds as the player asked."""

    @property
    @abstractmethod
    def is_alive(self):
        """False once the character has no health left."""

    def fighters(self):
        """The individual characters it is made of: just itself for a single character."""
        return [self]
