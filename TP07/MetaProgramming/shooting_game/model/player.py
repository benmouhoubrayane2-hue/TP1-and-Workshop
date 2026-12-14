"""Player: the wizard controlled by the user."""
import pygame
from model.character import Character
from model.controllable import Controllable
from model.powers import NormalPowers, Invincible
from model.weapons import MagicWand, FireStaff
from settings import (PLAYER_WIDTH, PLAYER_HEIGHT, PLAYER_SPEED, PLAYER_MAX_HEALTH,
                      PLAYER_INVULNERABLE_TIME)


class Player(Character, Controllable):
    """The wizard: moves and shoots as the controller says, inside the board.
    It implements Controllable directly (a monster needs an adapter for that)."""
    KIND = "player"
    SIZE = (PLAYER_WIDTH, PLAYER_HEIGHT)
    is_copy = False                             # see WizardCopy (model/team.py)

    def __init__(self, board, weapons=None):
        """`weapons`: any list of Weapon objects (DIP: given from outside)."""
        start = board.player_start
        super().__init__(start.x, start.y, PLAYER_SPEED, self.SIZE, PLAYER_MAX_HEALTH)
        self.board = board                      # the arena it must stay in
        self.score = 0
        self.direction = pygame.Vector2(0, 0)   # set by the controller
        self.facing = pygame.Vector2(0, -1)     # last direction moved; bolts fly this way
        self.trigger_pressed = False            # set by the controller

        # Weapons: the Player only knows the Weapon abstraction
        self.weapons = weapons if weapons is not None else [MagicWand(), FireStaff()]
        self._weapon_index = 0

        # Protection after being hit
        self._invulnerable = 0.0                # seconds left (the view makes the wizard blink)

        # Temporary abilities: decorators are added around these powers (Decorator)
        self.powers = NormalPowers()

    def update(self, dt):
        """Remember where we face, reload, move, stay inside the arena."""
        if self.direction.length_squared() > 0:
            self.facing = self.direction.normalize()
        for weapon in self.weapons:
            weapon.update(dt)                   # every weapon reloads
        self._invulnerable = max(0.0, self._invulnerable - dt)
        self.powers = self.powers.update(dt)    # an ability whose minute is over goes away
        self.speed = self.powers.speed(PLAYER_SPEED)
        self.move(self.direction, dt)
        self.board.keep_inside(self)

    # ---- Controllable: what the keyboard drives
    def steer(self, direction):
        self.direction = pygame.Vector2(direction)

    def pull_trigger(self, pressed):
        self.trigger_pressed = bool(pressed)

    def attack(self):
        shot = self.shoot()
        return [shot] if shot is not None else []

    # ---- temporary abilities (Decorator)
    def gain(self, power_class):
        """Wrap the powers in one more decorator (or give one more minute if it is active)."""
        active = self.powers.find(power_class)
        if active is not None:
            active.renew()
        else:
            self.powers = power_class(self.powers)

    @property
    def active_powers(self):
        """[(name, seconds left)], e.g. [("Invincible", 42.5), ("Fast", 10.0)]."""
        return self.powers.active()

    @property
    def is_invincible(self):
        return self.powers.find(Invincible) is not None

    @property
    def is_invulnerable(self):
        return self._invulnerable > 0

    def hit(self, amount):
        """Damage from an attack: ignored while still protected by the previous hit.
        Returns True if the hit counted."""
        if self.is_invulnerable:
            return False
        amount = self.powers.damage_taken(amount)
        if amount <= 0:                         # e.g. invincible
            return False
        self.take_damage(amount)
        self._invulnerable = PLAYER_INVULNERABLE_TIME
        return True

    @property
    def weapon(self):
        """The weapon currently in hand."""
        return self.weapons[self._weapon_index]

    def switch_weapon(self, index=None):
        """Take the weapon number `index`, or the next one if no index is given."""
        if index is None:
            index = self._weapon_index + 1
        self._weapon_index = index % len(self.weapons)

    def shoot(self):
        """Fire the current weapon: a new projectile, or None while it reloads."""
        start = self.pos + self.facing * (self.rect.height / 2)   # just in front of the wizard
        projectile = self.weapon.fire(start.x, start.y, self.facing, self.board)
        if projectile is not None:
            projectile.damage = self.powers.shot_damage(projectile.damage)
        return projectile
