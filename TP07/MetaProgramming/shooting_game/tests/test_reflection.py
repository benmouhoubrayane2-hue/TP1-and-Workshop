"""TP7 - Reflection, step 1: the worlds and the levels are read from files and their
objects are created by reflection (model/reflection.py, model/content.py,
loader/content_files.py, content/)."""
import json
import shutil

import pytest

from loader.content_files import load_content, load_worlds, FileLevelDirector, read_json
from model.content import DataWorld, ReflectiveSpawner
from model.game_model import GameModel
from model.monster import Monster
from model.monster_types import MONSTER_TYPES, FastMonster
from model.new_monsters import Zombie, Dragon, Robot
from model.power_ups import Star, Mirror
from model.reflection import ContentError, load_class, create, apply_settings, class_path
from model.rewards import HealthPotion, EnergyCell
from model.space_monsters import Alien, Ufo
from model.weapons import MagicWand, FireStaff, LaserGun, PlasmaCannon, Weapon
from model.worlds import WorldFactory
from settings import CONTENT_DIR

LEVELS = sorted((CONTENT_DIR / "levels").glob("*.json"))


def game_with(content=CONTENT_DIR):
    worlds, director = load_content(content)
    return GameModel(worlds=worlds, director=director)


@pytest.fixture
def content(tmp_path):
    """A copy of the content folder with no level: each test writes its own."""
    shutil.copytree(CONTENT_DIR / "worlds", tmp_path / "worlds")
    (tmp_path / "levels").mkdir()
    return tmp_path


def write_level(content, name, **data):
    data = {"world": "fantasy", "monsters": [{"kind": "zombie", "x": 0.5, "y": 0.1}], **data}
    (content / "levels" / name).write_text(json.dumps(data), encoding="utf-8")


# --- Reflection tools ----------------------------------------------------------------

def test_a_class_is_found_from_its_name():
    assert load_class("model.new_monsters.Dragon") is Dragon
    assert load_class("model.weapons.LaserGun", Weapon) is LaserGun
    assert load_class(class_path(Ufo)) is Ufo                  # name <-> class


@pytest.mark.parametrize("name, message", [
    ("Dragon", "give the module"),
    ("model.dragons.Dragon", "no module"),
    ("model.new_monsters.Unicorn", "no class 'Unicorn'"),
    ("model.weapons.LaserGun", "not a Monster"),
])
def test_a_wrong_name_is_refused_with_a_clear_message(name, message):
    with pytest.raises(ContentError, match=message):
        load_class(name, Monster)


def test_the_constructor_only_gets_the_arguments_it_asks_for(board, player):
    available = {"x": 100, "y": 120, "target": player, "board": board, "colour": "red"}
    zombie = create(Zombie, available)                         # (x, y, target)
    dragon = create(Dragon, available)                         # (x, y, target, board)
    assert zombie.pos == (100, 120) and zombie.target is player
    assert dragon.board is board
    with pytest.raises(ContentError, match="needs target"):
        create(Zombie, {"x": 1, "y": 1})


def test_settings_change_attributes_or_call_methods(player):
    zombie = Zombie(100, 100, player)
    apply_settings(zombie, {"speed": 10, "strengthen": 2})    # attribute, then method
    assert zombie.speed == 20 and zombie.max_health == 2 * Zombie.MAX_HEALTH
    with pytest.raises(ContentError, match="no attribute 'wings'"):
        apply_settings(zombie, {"wings": 2})
    with pytest.raises(ContentError, match="cannot be changed"):
        apply_settings(zombie, {"health": 5})                 # a read-only property


# --- Worlds read from files ------------------------------------------------------------

def test_the_worlds_are_read_from_their_files():
    worlds = load_worlds(CONTENT_DIR / "worlds")
    assert list(worlds) == ["fantasy", "space"]
    fantasy, space = worlds["fantasy"], worlds["space"]
    assert isinstance(fantasy, WorldFactory) and isinstance(fantasy, DataWorld)
    assert list(fantasy.create_spawners()) == ["zombie", "dragon", "classic"]   # keys 3, 4, 5
    assert fantasy.monsters["classic"] == MONSTER_TYPES
    assert [type(w) for w in fantasy.create_weapons()] == [MagicWand, FireStaff]
    assert [type(w) for w in space.create_weapons()] == [LaserGun, PlasmaCannon]
    assert isinstance(fantasy.create_reward(5, 5), HealthPotion)
    assert isinstance(space.create_reward(5, 5), EnergyCell)


@pytest.mark.parametrize("kind, cls", [("zombie", Zombie), ("dragon", Dragon), ("robot", Robot),
                                       ("alien", Alien), ("ufo", Ufo)])
def test_the_spawners_of_a_file_world_create_the_named_class(board, player, kind, cls):
    worlds = load_worlds(CONTENT_DIR / "worlds")
    spawner = {**worlds["fantasy"].create_spawners(), **worlds["space"].create_spawners()}[kind]
    assert isinstance(spawner, ReflectiveSpawner)
    assert type(spawner.spawn(board, player)) is cls


# --- Levels read from files ------------------------------------------------------------

@pytest.mark.parametrize("path", LEVELS, ids=lambda p: p.name)
def test_every_level_file_of_the_game_is_valid(path):
    worlds = load_worlds(CONTENT_DIR / "worlds")
    director = FileLevelDirector(CONTENT_DIR / "levels", worlds)
    level = director.make_level(LEVELS.index(path) + 1)
    assert level.source == path.name and level.monsters and level.title


def test_the_levels_come_from_the_files_then_from_the_recipe():
    worlds, director = load_content(CONTENT_DIR)
    levels = [director.make_level(n) for n in range(1, 5)]
    assert [lv.title for lv in levels] == ["The Dungeon", "Orbital Station", "The Dark Forest",
                                           "Asteroid Belt"]
    assert [lv.world.NAME for lv in levels] == ["fantasy", "space", "fantasy", "space"]
    assert [lv.background for lv in levels] == ["dungeon", "space", "forest", "space"]
    assert [lv.difficulty for lv in levels] == [1.0, 1.15, 1.3, 1.45]
    assert [lv.source for lv in levels] == [p.name for p in LEVELS[:4]]
    after = director.make_level(len(LEVELS) + 1)               # no more files: the recipe
    assert after.source == "" and after.title == f"Generated level {len(LEVELS) + 1}"


def test_the_game_creates_the_objects_named_in_the_level_file():
    game = game_with()
    data = read_json(LEVELS[0])
    assert game.plan.title == "The Dungeon" and game.info()["Map"] == "The Dungeon"
    for monster, wanted in zip(game.monsters, data["monsters"]):
        assert monster.pos == game.place(wanted["x"], wanted["y"])
    assert [type(m) for m in game.monsters][:2] == [Zombie, Dragon]
    game.next_level()
    game.next_level()                                          # level 3: a star is placed
    star = next(r for r in game.rewards if isinstance(r, Star))
    assert star.pos == game.place(0.5, 0.6) and star.time_left == 30


def test_a_level_file_can_change_the_monsters(content):
    write_level(content, "a.json", monsters=[
        {"kind": "classic", "x": 0.3, "y": 0.2, "set": {"speed": 10, "POINTS": 5}}])
    game = game_with(content)
    monster = game.monsters.sprites()[0]
    assert monster.speed == 10 and monster.POINTS == 5


def test_a_level_file_is_read_when_its_level_starts(content):
    write_level(content, "1.json")
    game = game_with(content)
    write_level(content, "2.json", world="space", title="Added while playing",
                monsters=[{"kind": "ufo", "x": 0.5, "y": 0.2}],
                items=[{"type": "model.power_ups.Mirror", "x": 0.5, "y": 0.6}])
    game.next_level()                                          # the game was not restarted
    assert game.plan.title == "Added while playing"
    assert [type(m) for m in game.monsters] == [Ufo]
    assert [type(r) for r in game.rewards] == [Mirror]


@pytest.mark.parametrize("data, message", [
    ({"world": "moon"}, "unknown world 'moon'"),
    ({"monsters": [{"kind": "robot", "x": 0.5, "y": 0.1}]}, "no monster 'robot' in the world fantasy"),
    ({"monsters": [{"kind": "zombie", "x": 1.5, "y": 0.1}]}, "outside the board"),
    ({"bosses": []}, "unknown key"),
    ({"items": [{"type": "model.power_ups.Wand", "x": 0.5, "y": 0.5}]}, "no class 'Wand'"),
    ({"monsters": []}, "at least one monster"),
])
def test_a_wrong_level_file_is_refused_with_its_name(content, data, message):
    write_level(content, "broken.json", **data)
    with pytest.raises(ContentError, match="broken.json") as error:
        game_with(content)
    assert message in str(error.value)


def test_the_model_does_not_read_files_main_gives_it_the_content():
    source = (CONTENT_DIR.parent / "main.py").read_text(encoding="utf-8")
    assert "load_content(CONTENT_DIR)" in source and "GameModel(worlds=worlds, director=director)" in source
    model_files = "\n".join(p.read_text(encoding="utf-8") for p in (CONTENT_DIR.parent / "model").glob("*.py"))
    assert "open(" not in model_files and "read_text" not in model_files
