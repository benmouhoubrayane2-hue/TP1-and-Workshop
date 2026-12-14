"""GameModel: the state and the rules of the game (the M of MVC).

It holds the board, the player, the monsters and the projectiles, applies the
rules every frame and records what happened as GameEvents. It never draws,
never plays a sound and never reads the keyboard.
"""
import itertools
import math
import random

import pygame
from settings import WIDTH, HEIGHT, KNOCKBACK_DISTANCE
from model.board import GameBoard
from model.player import Player
from model.monster_player import MonsterPlayer
from model.power_ups import PowerUp, POWER_UPS
from model.team import PlayerGroup, WizardCopy
from model.worlds import default_worlds
from model.level_builder import LevelDirector
from model.reflection import apply_settings, create, load_class
from model.rewards import Reward
from model.abilities import Shooter
from model.damage import ResistanceCalculator
from model.game_interface import GameModelInterface
from model.events import (GameEvent, SHOT, HIT, MONSTER_DEFEATED, PLAYER_HURT, GAME_OVER,
                          REWARD, LEVEL)

PLAYING = "Playing"
PAUSED = "Paused"
GAME_OVER_STATUS = "Game over"
LEVEL_GOAL = LevelDirector.GOAL     # points needed to finish each level
PLACED_REWARD_LIFETIME = 30         # seconds: rewards placed by the level last longer
REWARD_CHANCE = 0.25     # chance that a defeated monster leaves a reward of its world
POWER_UP_CHANCE = 0.5    # chance that it leaves a power-up instead (mirror, star, boots, sword)
MAX_COPIES = 6           # copies of the wizard at the same time
COPY_PLACES = [(-100, 0), (100, 0), (-200, 0), (200, 0), (-100, 110), (100, 110)]   # beside him


class GameModel(GameModelInterface):

    def __init__(self, damage_calculator=None, width=WIDTH, height=HEIGHT, spawners=None, worlds=None,
                 director=None):
        """`damage_calculator`: any DamageCalculator (DIP: the model depends on the abstraction).
        `worlds`: the WorldFactory of each level (Abstract Factory) - monsters, weapons, rewards.
        `director`: builds each Level with a LevelBuilder (Builder pattern).
        `spawners`: optional {name: MonsterSpawner} used instead of the worlds' monsters.
        main.py gives the worlds and the director read from the content files (Reflection)."""
        self.damage_calculator = damage_calculator or ResistanceCalculator()
        self.worlds = list(worlds) if worlds else default_worlds()
        self.director = director or LevelDirector(self.worlds)
        self._fixed_spawners = dict(spawners) if spawners else None
        self.width = width
        self.height = height
        self.reset()

    # ------------------------------------------------------------------ state
    def reset(self):
        """Create a new board, player and monsters (start or restart a game)."""
        self.board = GameBoard(self.width, self.height)
        self.player = Player(self.board)
        self.team = self.player                    # the wizard alone, or a PlayerGroup (Composite)
        self.copies = pygame.sprite.Group()        # copies of the wizard (Mirror)
        self.objects = pygame.sprite.Group()       # everything else that updates itself
        self.monsters = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bolts = pygame.sprite.Group()   # fired by Shooter monsters
        self.rewards = pygame.sprite.Group()       # dropped by defeated monsters
        self.level_items = pygame.sprite.Group()   # items placed by the level (they end with it)
        self._message = None                       # (text, note) shown over the game
        self.second_bolts = pygame.sprite.Group()  # the enemy bolts fired by player 2
        two_players = getattr(self, "second_player", None) is not None
        self.second_player = None                  # MonsterPlayer (Adapter) in two-player mode
        self.reward_chance = REWARD_CHANCE
        self.power_up_chance = POWER_UP_CHANCE
        self._power_ups = itertools.cycle(POWER_UPS)   # each power-up in turn: mirror first
        self.game_over = False
        self.paused = False
        self.events = []                           # what happened since the view last looked
        self.level = 1
        self.start_level()
        self.goal = self.plan.goal_points
        if two_players:                            # a restart keeps the two-player mode
            self.join_second_player()

    # ------------------------------------------------------------ levels & worlds
    @property
    def world(self):
        """The WorldFactory of the current level (chosen by the level)."""
        return self.plan.world

    @property
    def world_name(self):
        return self.world.NAME

    @property
    def background_name(self):
        """The arena picture chosen by the level (the view shows it)."""
        return self.plan.background

    @property
    def level_goal(self):
        return self.goal

    def place(self, fx, fy):
        """A position given as fractions of the board -> a point on the board."""
        r = self.board.rect
        return pygame.Vector2(r.left + fx * r.width, r.top + fy * r.height)

    def start_level(self):
        """Ask the director for the Level (Builder) and set it up: world, weapons,
        monsters at their positions, rewards at their positions, difficulty."""
        self.plan = self.director.make_level(self.level)
        self.spawners = self._fixed_spawners or self.plan.world.create_spawners()
        self.player.weapons = list(self.plan.weapons)
        self.player.switch_weapon(0)
        for copy in self.copies:                   # the copies take the weapons of the new world
            copy.weapons = [type(w)() for w in self.plan.weapons]
            copy.switch_weapon(0)
        for group in (self.monsters, self.bullets, self.enemy_bolts, self.rewards):
            for obj in list(group):
                if not isinstance(obj, PowerUp) or self.level_items.has(obj):
                    obj.kill()                     # dropped power-ups belong to no world: they stay
        self.player.heal(self.player.max_health)
        for kind, fx, fy, *settings in self.plan.monsters:
            spawner = self.spawners.get(kind) or next(iter(self.spawners.values()))
            pos = self.place(fx, fy)
            monster = spawner.create_monster(pos.x, pos.y, self.player, self.board)
            self.add_monster(apply_settings(monster, settings[0] if settings else None))
        for fx, fy in self.plan.rewards:
            self.drop_reward(self.place(fx, fy), lifetime=PLACED_REWARD_LIFETIME)
        for item_class, fx, fy in self.plan.items:  # any reward class named by the level file
            pos = self.place(fx, fy)
            item = create(item_class, {"x": pos.x, "y": pos.y, "lifetime": PLACED_REWARD_LIFETIME})
            self.rewards.add(item)
            self.objects.add(item)
            self.level_items.add(item)
        if self.second_player is not None:         # player 2 drives a monster of the new level
            self.give_monster_to_second_player()

    def next_level(self):
        """Go to the next level, in the next world - only when the level's goal is reached."""
        if self.game_over:
            return
        self.level += 1
        self.start_level()
        self.goal = self.score + self.plan.goal_points
        self.events.append(GameEvent(LEVEL, pygame.Vector2(self.player.pos), self.level, name=self.world.NAME))

    @property
    def score(self):
        return self.player.score

    @property
    def status(self):
        if self.game_over:
            return GAME_OVER_STATUS
        return PAUSED if self.paused else PLAYING

    def info(self):
        """What the information panel shows, as plain data (the view decides how).
        A pair (current, maximum) is shown as a bar."""
        return {
            "Score": self.score,
            "Health": (self.player.health, self.player.max_health),
            "Level": f"{self.level} - {self.world.NAME.title()}",
            "Map": self.plan.title or "-",
            "Next level": (self.score, self.level_goal),
            "Difficulty": f"x{self.plan.difficulty:.2f}  ({len(self.plan.monsters)} monsters)",
            "Weapon": self.player.weapon.NAME,
            "Powers": self.powers_info(),
            "Copies": self.copies_info(),
            "Player 2": self.second_player_info(),
            "Status": self.status,
        }

    def powers_info(self):
        powers = self.player.active_powers
        return ", ".join(f"{name} {math.ceil(left)}s" for name, left in powers) if powers else "none"

    def copies_info(self):
        if not self.copies:
            return "none"
        left = min(copy.time_left for copy in self.copies)
        return f"{len(self.copies)}  ({math.ceil(left)}s)"

    def second_player_info(self):
        p2 = self.second_player
        return f"{p2.name}  ({p2.score} dmg)" if p2 is not None else "M to join"

    def spawn_monster(self):
        """Ask a random spawner (Factory Method) for a monster and register it."""
        spawner = random.choice(list(self.spawners.values()))
        self.add_monster(spawner.spawn(self.board, target=self.player))

    def summon(self, name):
        """Create a monster of the kind `name` now ("on demand", keys 3/4/5).
        Returns False if there is no spawner of that name or the game is stopped."""
        if self.game_over or self.paused or name not in self.spawners:
            return False
        self.add_monster(self.spawners[name].spawn(self.board, target=self.player))
        return True

    def summon_slot(self, number):
        """Summon the monster number 0, 1 or 2 of the current world (keys 3, 4, 5)."""
        names = list(self.spawners)
        return number < len(names) and self.summon(names[number])

    def add_monster(self, monster):
        """Every new monster gets the difficulty of the current level."""
        if self.plan.difficulty != 1:
            monster.strengthen(self.plan.difficulty)
        self.monsters.add(monster)
        self.objects.add(monster)

    # ------------------------------------------- second player (Adapter pattern)
    @property
    def has_second_player(self):
        return self.second_player is not None

    def is_driven(self, monster):
        """True for the monster player 2 is driving (the computer does not move it)."""
        return self.second_player is not None and self.second_player.monster is monster

    def join_second_player(self):
        """M key: player 2 takes a monster - or the next one if they already drive one."""
        if self.game_over or self.paused:
            return False
        if self.second_player is None:
            self.second_player = MonsterPlayer(self.board)
        return self.give_monster_to_second_player(next_one=True)

    def leave_second_player(self):
        """L key: the monster goes back to the computer; single-player mode again."""
        if self.second_player is None:
            return
        monster = self.second_player.monster
        self.second_player.release()
        if monster is not None and monster.alive():
            self.objects.add(monster)              # its own AI runs again
        self.second_player = None

    def give_monster_to_second_player(self, next_one=False):
        """Adapt a monster of the board for player 2: the next one in the list, or else
        the one farthest from the wizard (a fair start)."""
        monsters = [m for m in self.monsters if m.is_alive]
        if not monsters:
            return False
        current = self.second_player.monster
        if next_one and current in monsters and len(monsters) > 1:
            monster = monsters[(monsters.index(current) + 1) % len(monsters)]
        else:
            monster = max(monsters, key=lambda m: m.pos.distance_to(self.player.pos))
        if current is not None and current is not monster and current.alive():
            self.objects.add(current)              # the previous one: driven by the computer again
        self.second_player.control(monster)
        self.objects.remove(monster)               # its AI no longer runs: player 2 drives it
        return True

    def move_second_player(self, direction):
        if self.second_player is not None:
            self.second_player.steer(direction)

    def set_second_trigger(self, pressed):
        if self.second_player is not None:
            self.second_player.pull_trigger(pressed)

    # ------------------------------------------- copies of the wizard (Composite)
    def duplicate_player(self, count=2):
        """Mirror: `count` copies of the wizard appear beside him for one minute. They form
        a group, added to the team: the team becomes a group that contains a group."""
        count = min(count, MAX_COPIES - len(self.copies))
        if count <= 0:
            return None
        first = len(self.copies)
        copies = [WizardCopy(self.player, COPY_PLACES[first + i]) for i in range(count)]
        squad = PlayerGroup(*copies)
        squad.steer(self.player.direction)         # they join the team with its current orders
        squad.pull_trigger(self.player.trigger_pressed)
        if self.team is self.player:
            self.team = PlayerGroup(self.player)
        self.team.add(squad)
        self.copies.add(*copies)
        return squad

    def forget_gone_copies(self):
        """Copies whose minute is over or that have no health left disappear; with no copy
        left, the team is the wizard alone again."""
        for copy in list(self.copies):
            if not copy.is_alive:
                copy.kill()
        if not self.copies and self.team is not self.player:
            self.team = self.player

    # ------------------------------------------------ messages and items (tutorial)
    @property
    def message(self):
        return self._message

    def show_message(self, text, note=""):
        self._message = (text, note) if text else None

    def drop_item(self, type_name, dx=0, dy=0):
        """Put an item near the wizard; the class is found from its name by reflection
        (e.g. "model.power_ups.Star")."""
        item_class = load_class(type_name, Reward)
        r = self.board.rect
        x = min(max(self.player.pos.x + dx, r.left + 30), r.right - 30)
        y = min(max(self.player.pos.y + dy, r.top + 30), r.bottom - 30)
        item = create(item_class, {"x": x, "y": y, "lifetime": PLACED_REWARD_LIFETIME})
        self.rewards.add(item)
        self.objects.add(item)
        return item

    def drawables(self):
        """What the view draws, back to front."""
        return [*self.rewards, *self.monsters, *self.copies, self.player, *self.bullets, *self.enemy_bolts]

    def pop_events(self):
        """Give the events to the view and forget them."""
        events, self.events = self.events, []
        return events

    # --------------------------------------------- commands (from the controller)
    def move_player(self, direction):
        self.team.steer(direction)               # one wizard or the whole group: same call

    def set_trigger(self, pressed):
        self.team.pull_trigger(pressed)

    def switch_weapon(self, index=None):
        for fighter in self.team.fighters():     # each one individually
            fighter.switch_weapon(index)

    def toggle_pause(self):
        """Freeze or unfreeze the game (not once it is over)."""
        if not self.game_over:
            self.paused = not self.paused

    def restart(self):
        """Start a new game - only allowed once the current one is over."""
        if self.game_over:
            self.reset()

    # ------------------------------------------------------------------ rules
    def update(self, dt):
        """Every object updates itself, then shooting and hits are resolved."""
        if self.game_over or self.paused:
            return
        self.team.update(dt)               # the wizard, or the wizard and his copies (Composite)
        self.forget_gone_copies()
        self.objects.update(dt)            # polymorphism: monsters, projectiles AND rewards
        if self.second_player is not None:
            self.second_player.update(dt)  # the driven monster moves as player 2 asks

        if self.team.trigger_pressed:
            for bullet in self.team.attack():          # one shot per wizard that is ready
                self.bullets.add(bullet)
                self.objects.add(bullet)
                self.events.append(GameEvent(SHOT, pygame.Vector2(bullet.pos), name=bullet.KIND))

        for monster in self.monsters:      # only monsters that CAN shoot are asked to
            if isinstance(monster, Shooter) and not self.is_driven(monster):
                bolt = monster.shoot()
                if bolt:
                    self.enemy_bolts.add(bolt)
                    self.objects.add(bolt)

        if self.second_player is not None and self.second_player.trigger_pressed:
            for bolt in self.second_player.attack():    # shoots where it faces, or charges
                self.enemy_bolts.add(bolt)
                self.second_bolts.add(bolt)
                self.objects.add(bolt)
                self.events.append(GameEvent(SHOT, pygame.Vector2(bolt.pos), name=bolt.KIND))

        self.handle_hits()

    def handle_hits(self):
        """Projectiles that touch a monster disappear and damage it; monsters and
        enemy bolts that touch the wizard hurt him."""
        hits = pygame.sprite.groupcollide(self.monsters, self.bullets, False, True)
        for monster, bullets in hits.items():
            for bullet in bullets:
                damage = self.damage_calculator.compute(bullet.damage, bullet.damage_type, monster)
                monster.take_damage(damage)
                self.events.append(GameEvent(HIT, pygame.Vector2(monster.pos.x, monster.rect.top),
                                             damage, bullet.damage))
            if not monster.is_alive:
                driven = self.is_driven(monster)
                monster.kill()
                self.player.score += monster.POINTS
                self.events.append(GameEvent(MONSTER_DEFEATED, pygame.Vector2(monster.pos), monster.POINTS))
                roll = random.random()
                if roll < self.reward_chance:
                    self.drop_reward(monster.pos)
                elif roll < self.reward_chance + self.power_up_chance:
                    self.drop_power_up(monster.pos)
                self.spawn_monster()
                if driven:                         # player 2 lost their monster: take another one
                    self.give_monster_to_second_player()

        fighters = self.team.fighters()            # the wizard and each of his copies
        for fighter in fighters:                   # a copy can pick up a reward for the wizard
            for reward in pygame.sprite.spritecollide(fighter, self.rewards, True):
                self.collect(reward)

        for fighter in fighters:
            for bolt in pygame.sprite.spritecollide(fighter, self.enemy_bolts, False):
                from_second_player = self.second_bolts.has(bolt)
                bolt.kill()
                if self.hurt(fighter, bolt.damage) and from_second_player and self.second_player:
                    self.second_player.score += bolt.damage

        for fighter in fighters:
            for monster in pygame.sprite.spritecollide(fighter, self.monsters, False):
                if self.hurt(fighter, monster.CONTACT_DAMAGE):
                    if self.is_driven(monster):
                        self.second_player.score += monster.CONTACT_DAMAGE
                    self.knock_back(monster, fighter)
        self.forget_gone_copies()

        if not self.player.is_alive and not self.game_over:
            self.game_over = True
            self.events.append(GameEvent(GAME_OVER, pygame.Vector2(self.player.pos), self.score))
        elif not self.game_over and self.score >= self.level_goal:
            self.next_level()              # goal reached (only if the wizard is still alive)

    def drop_reward(self, pos, lifetime=None):
        """The current world decides which reward appears (Abstract Factory)."""
        reward = self.world.create_reward(pos.x, pos.y)
        if lifetime is not None:
            reward.time_left = lifetime
        self.rewards.add(reward)
        self.objects.add(reward)

    def drop_power_up(self, pos, power_up=None):
        """A mirror, a star, boots or a sword - each one in turn (or the one asked for)."""
        power_up = power_up or next(self._power_ups)
        item = power_up(pos.x, pos.y)
        self.rewards.add(item)
        self.objects.add(item)
        return item

    def collect(self, reward):
        """The reward acts on the wizard; a mirror also makes copies of him."""
        reward.apply(self.player)
        if getattr(reward, "COPIES", 0):
            self.duplicate_player(reward.COPIES)
        self.events.append(GameEvent(REWARD, pygame.Vector2(reward.pos), name=reward.KIND))

    def hurt_player(self, amount):
        return self.hurt(self.player, amount)

    def hurt(self, fighter, amount):
        """Hurt the wizard or one of his copies. Returns True if the hit counted."""
        if fighter.hit(amount):
            self.events.append(GameEvent(PLAYER_HURT, pygame.Vector2(fighter.pos), amount))
            return True
        return False

    def knock_back(self, monster, fighter=None):
        """Push a monster away from the wizard (or the copy) it bit, so it does not stick to him."""
        fighter = fighter or self.player
        away = monster.pos - fighter.pos
        if away.length_squared() == 0:
            away = pygame.Vector2(0, -1)
        monster.pos += away.normalize() * KNOCKBACK_DISTANCE
        self.board.keep_inside(monster)
