"""The wizard and his copies (Composite pattern).

    Component : Controllable - steer(), pull_trigger(), attack(), update(), is_alive,
                fighters(). The game drives every character through it.
    Leaves    : Player (the wizard) and WizardCopy (a copy that lasts one minute).
    Composite : PlayerGroup - several Controllables (leaves or other groups) that move
                and shoot together. It is driven exactly like a single wizard.

The game keeps one `team`: the wizard alone, or a PlayerGroup when copies are there.
Its code is the same in both cases (move, shoot, update). The copies can also be
treated one by one through fighters(): each one can be hit, and dies on its own.
"""
import pygame
from model.controllable import Controllable
from model.health import Health
from model.player import Player
from model.powers import ABILITY_TIME


class PlayerGroup(Controllable):
    """Composite: a group of characters (or of groups) driven as one."""

    def __init__(self, *children):
        self.children = list(children)

    # ---- managing the children
    def add(self, child):
        self.children.append(child)

    def remove(self, child):
        self.children.remove(child)

    def fighters(self):
        """Every individual character, also those inside sub-groups."""
        return [fighter for child in self.children for fighter in child.fighters()]

    # ---- Controllable: each order is passed to every child
    @property
    def trigger_pressed(self):
        return any(child.trigger_pressed for child in self.children)

    @property
    def is_alive(self):
        return any(child.is_alive for child in self.children)

    def steer(self, direction):
        for child in self.children:
            child.steer(direction)

    def pull_trigger(self, pressed):
        for child in self.children:
            child.pull_trigger(pressed)

    def attack(self):
        """Everybody fires: the list of all the new projectiles."""
        return [shot for child in self.children for shot in child.attack()]

    def update(self, dt):
        """Everybody moves; the characters that are gone (dead, or their minute is
        over) and the empty groups leave the group."""
        for child in self.children:
            child.update(dt)
        self.children = [child for child in self.children if child.is_alive]


class WizardCopy(Player):
    """Leaf: a copy of the wizard. Same picture, its own weapons and health;
    it disappears after one minute or when it has no health left."""
    MAX_HEALTH = 40
    LIFETIME = ABILITY_TIME
    is_copy = True

    def __init__(self, original, offset=(0, 0)):
        super().__init__(original.board, weapons=[type(w)() for w in original.weapons])
        self._health = Health(self.MAX_HEALTH)
        self.switch_weapon(original.weapons.index(original.weapon))
        self.facing = pygame.Vector2(original.facing)
        self.pos = original.pos + pygame.Vector2(offset)
        self.sync_rect()
        self.board.keep_inside(self)
        self.time_left = self.LIFETIME

    @property
    def is_alive(self):
        return super().is_alive and self.time_left > 0

    def update(self, dt):
        self.time_left -= dt
        super().update(dt)
