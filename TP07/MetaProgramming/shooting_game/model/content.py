"""Worlds and levels described by DATA (plain dictionaries) and created by reflection.

A world's data names its monsters, weapons and reward as class names
("model.new_monsters.Dragon"); DataWorld is a WorldFactory (Abstract Factory) whose
products are created by reflection from those names. A level's data gives its world,
background, monsters and their positions, rewards, items, difficulty and goal;
level_from_data() hands them to the LevelBuilder (Builder).

The model never reads a file: the loader package reads the content files and gives
their data to these functions.
"""
import random

from model.level_builder import LevelDirector
from model.monster import Monster
from model.reflection import ContentError, load_class, create
from model.rewards import Reward
from model.spawners import MonsterSpawner
from model.weapons import Weapon
from model.worlds import WorldFactory

WORLD_KEYS = {"name", "backgrounds", "monsters", "weapons", "reward"}
LEVEL_KEYS = {"title", "world", "background", "difficulty", "goal", "monsters",
              "rewards", "items", "weapons"}
MONSTER_KEYS = {"kind", "x", "y", "set"}


def check_keys(data, allowed, where):
    unknown = set(data) - allowed
    if unknown:
        raise ContentError(f"{where}: unknown key(s) {', '.join(sorted(unknown))}")


def check_position(x, y, where):
    if not (0 < x < 1 and 0 < y < 1):
        raise ContentError(f"{where}: position ({x}, {y}) is outside the board (0..1)")


# ------------------------------------------------------------------------- worlds
class ReflectiveSpawner(MonsterSpawner):
    """Factory Method: creates the monster class(es) named in the world's data."""

    def __init__(self, name, classes):
        self.NAME = name
        self.classes = list(classes)

    def create_monster(self, x, y, target, board):
        cls = random.choice(self.classes)
        return create(cls, {"x": x, "y": y, "target": target, "board": board})


class DataWorld(WorldFactory):
    """Abstract Factory whose families come from data."""

    def __init__(self, name, monsters, weapons, reward, backgrounds=None, source=""):
        self.NAME = name
        self.monsters = dict(monsters)           # kind -> [monster classes]
        self.weapons = list(weapons)             # weapon classes
        self.reward = reward                     # reward class
        self.backgrounds = list(backgrounds or [name])
        self.source = source                     # where the data came from

    def create_spawners(self):
        return {kind: ReflectiveSpawner(kind, classes) for kind, classes in self.monsters.items()}

    def create_weapons(self):
        return [create(cls, {}) for cls in self.weapons]

    def create_reward(self, x, y):
        return create(self.reward, {"x": x, "y": y})


def world_from_data(data, default_name, where):
    """A DataWorld from a dictionary; every class name is checked by reflection."""
    check_keys(data, WORLD_KEYS, where)
    try:
        monsters = {kind: [load_class(p, Monster) for p in (paths if isinstance(paths, list) else [paths])]
                    for kind, paths in data["monsters"].items()}
        weapons = [load_class(p, Weapon) for p in data["weapons"]]
        reward = load_class(data["reward"], Reward)
    except KeyError as error:
        raise ContentError(f"{where}: missing key {error}") from None
    except ContentError as error:
        raise ContentError(f"{where}: {error}") from None
    if not monsters or not weapons:
        raise ContentError(f"{where}: a world needs monsters and weapons")
    return DataWorld(data.get("name", default_name), monsters, weapons, reward,
                     data.get("backgrounds"), source=where)


# ------------------------------------------------------------------------- levels
def level_from_data(data, number, worlds, builder, where, default_title=""):
    """The Level described by `data`, built step by step with the LevelBuilder."""
    check_keys(data, LEVEL_KEYS, where)
    if data.get("world") not in worlds:
        raise ContentError(f"{where}: unknown world '{data.get('world')}' "
                           f"(worlds: {', '.join(worlds)})")
    world = worlds[data["world"]]
    b = builder.reset(number)
    b.set_world(world)
    b.set_title(data.get("title", default_title))
    b.set_source(where)
    b.set_background(data.get("background", world.backgrounds[0]))
    for i, m in enumerate(data.get("monsters", [])):
        spot = f"{where}, monster {i + 1}"
        check_keys(m, MONSTER_KEYS, spot)
        if m.get("kind") not in world.monsters:
            raise ContentError(f"{spot}: no monster '{m.get('kind')}' in the world "
                               f"{world.NAME} ({', '.join(world.monsters)})")
        check_position(m["x"], m["y"], spot)
        b.add_monster(m["kind"], m["x"], m["y"], settings=m.get("set"))
    for i, r in enumerate(data.get("rewards", [])):
        check_position(r["x"], r["y"], f"{where}, reward {i + 1}")
        b.add_reward(r["x"], r["y"])
    for i, item in enumerate(data.get("items", [])):
        spot = f"{where}, item {i + 1}"
        check_position(item["x"], item["y"], spot)
        try:
            b.add_item(load_class(item["type"], Reward), item["x"], item["y"])
        except ContentError as error:
            raise ContentError(f"{spot}: {error}") from None
    if "weapons" in data:
        try:
            b.set_weapons([create(load_class(p, Weapon), {}) for p in data["weapons"]])
        except ContentError as error:
            raise ContentError(f"{where}: {error}") from None
    b.set_difficulty(data.get("difficulty", 1.0))
    b.set_goal(data.get("goal", LevelDirector.GOAL))
    try:
        return b.build()
    except ValueError as error:
        raise ContentError(f"{where}: {error}") from None
