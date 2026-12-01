"""MonsterPlayer: a second player drives an existing monster (Adapter pattern).

    Target  : Controllable  - what the game expects from a character driven by a human
              (steer, pull_trigger, attack, update, is_alive).
    Adaptee : any Monster   - Zombie, Dragon, Robot, Alien, Ufo... It only knows how to
              chase its `target` (update) and, for some of them, how to shoot at it (shoot).
    Adapter : MonsterPlayer - translates the keyboard orders into what a monster understands.

The Monster classes are NOT modified: the adapter only uses what every monster already
has (pos, speed, target, update(), shoot()). The trick: the monster still "chases its
target", but the target is a waypoint that the adapter moves where player 2 wants to go.
So each monster keeps its own way of moving (the zombie lurches, the dragon flies in
waves, the robot moves along the grid...).
"""
import pygame
from model.abilities import Shooter
from model.controllable import Controllable


class Waypoint:
    """The point the driven monster chases; the adapter places it."""

    def __init__(self, pos):
        self.pos = pygame.Vector2(pos)


class MonsterPlayer(Controllable):
    """Adapter: Monster -> Controllable."""
    LOOK_AHEAD = 160          # px: distance of the waypoint in front of the monster
    CHARGE_TIME = 0.35        # s: a monster that cannot shoot charges instead
    CHARGE_SPEED = 2.5        # its speed is multiplied by this while charging
    CHARGE_COOLDOWN = 1.5     # s between two charges

    def __init__(self, board, monster=None):
        self.board = board                   # the driven monster must stay in the arena
        self.monster = None                  # the adaptee
        self.score = 0                       # damage player 2 has done to the wizard
        self.direction = pygame.Vector2(0, 0)
        self.facing = pygame.Vector2(0, 1)   # monsters come from the top: they face down
        self.trigger_pressed = False
        self._charge = 0.0
        self._charge_reload = 0.0
        self._normal_speed = None
        if monster is not None:
            self.control(monster)

    # ------------------------------------------------- which monster is driven
    def control(self, monster):
        """Take control of `monster`; the previous one (if any) is given back to the computer."""
        self.release()
        self.monster = monster
        self._chased = monster.target          # remembered, to give it back later
        self._waypoint = Waypoint(monster.pos)
        monster.target = self._waypoint        # from now on it follows player 2

    def release(self):
        """The monster chases the wizard again, as before."""
        if self.monster is not None:
            self._stop_charge()
            self.monster.target = self._chased
            self.monster = None

    @property
    def name(self):
        return self.monster.KIND.replace("_", " ").title() if self.monster else "-"

    @property
    def pos(self):
        return self.monster.pos

    @property
    def rect(self):
        return self.monster.rect

    @property
    def can_shoot(self):
        return isinstance(self.monster, Shooter)

    @property
    def is_charging(self):
        return self._charge > 0

    # ------------------------------------------------------------ Controllable
    @property
    def is_alive(self):
        return self.monster is not None and self.monster.is_alive

    def steer(self, direction):
        self.direction = pygame.Vector2(direction)

    def pull_trigger(self, pressed):
        self.trigger_pressed = bool(pressed)

    def update(self, dt):
        """Put the waypoint where player 2 is going, then let the monster move its own way."""
        if not self.is_alive:
            return
        if self.direction.length_squared() > 0:
            self.facing = self.direction.normalize()
        self._charge_reload = max(0.0, self._charge_reload - dt)
        if self._charge > 0:
            self._charge -= dt
            if self._charge <= 0:
                self._stop_charge()
        self._place_waypoint()
        self.monster.update(dt)                # Monster's own update(): chase the waypoint
        self.board.keep_inside(self.monster)

    def attack(self):
        """Fire key: a monster that can shoot fires where it faces (with its own projectile
        and reload time); a monster that cannot shoot charges forward instead."""
        if not self.is_alive:
            return []
        if self.can_shoot:
            self._waypoint.pos = self.monster.pos + self.facing * self.LOOK_AHEAD   # aim
            projectile = self.monster.shoot()
            self._place_waypoint()
            return [projectile] if projectile is not None else []
        if self._charge_reload <= 0 and self.monster.speed > 0:
            self._charge = self.CHARGE_TIME
            self._charge_reload = self.CHARGE_COOLDOWN
            self._normal_speed = self.monster.speed
            self.monster.speed *= self.CHARGE_SPEED
        return []

    # ----------------------------------------------------------------- helpers
    def _place_waypoint(self):
        if self._charge > 0:
            ahead = self.facing                            # a charge goes straight on
        elif self.direction.length_squared() > 0:
            ahead = self.direction.normalize()
        else:
            ahead = pygame.Vector2(0, 0)                   # no key: the monster stays
        self._waypoint.pos = self.monster.pos + ahead * self.LOOK_AHEAD

    def _stop_charge(self):
        if self._normal_speed is not None and self.monster is not None:
            self.monster.speed = self._normal_speed
        self._normal_speed = None
        self._charge = 0.0
