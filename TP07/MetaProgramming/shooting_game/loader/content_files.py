"""Reads the game's content files (content/worlds, content/levels).

The model never names a file: this package reads the files and gives their data to
model/content.py, which creates the objects by reflection.

- content/worlds/<name>.json : one world (its monsters, weapons and reward).
- content/levels/<file>.json : one level. The files are taken in the order of their
  names, and each one is read WHEN ITS LEVEL STARTS: a file added while the game runs is
  used too. After the last file the levels go on with the usual recipe (LevelDirector).
Adding a level or a world = adding a file: no line of the game's code changes.
"""
import json
from pathlib import Path

from model.content import world_from_data, level_from_data
from model.level_builder import LevelBuilder, LevelDirector
from model.reflection import ContentError


def read_json(path):
    path = Path(path)
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        raise ContentError(f"{path.name}: not valid JSON ({error})") from None


def load_worlds(folder):
    """{name: DataWorld} for every world file of the folder, in the order of the names."""
    worlds = {}
    for path in sorted(Path(folder).glob("*.json")):
        world = world_from_data(read_json(path), path.stem, path.name)
        worlds[world.NAME] = world
    if not worlds:
        raise ContentError(f"no world file in {folder}")
    return worlds


class FileLevelDirector:
    """Director of the Builder pattern that takes each level's recipe from a file."""

    def __init__(self, folder, worlds, builder=None):
        self.folder = Path(folder)
        self.worlds = dict(worlds)
        self.builder = builder or LevelBuilder()
        self.recipe = LevelDirector(list(self.worlds.values()), self.builder)

    def level_files(self):
        """Read again at each level: a file added while the game runs is used too."""
        return sorted(self.folder.glob("*.json"))

    def make_level(self, number):
        files = self.level_files()
        if number <= len(files):
            path = files[number - 1]
            return level_from_data(read_json(path), number, self.worlds, self.builder,
                                   path.name, default_title=path.stem)
        level = self.recipe.make_level(number)         # no more files: the usual recipe
        level.title = f"Generated level {number}"
        return level


def level_table(director):
    """One line per level file (file, title, world, monsters, difficulty, items), read and
    checked the same way as when the level starts."""
    rows = []
    for number, path in enumerate(director.level_files(), start=1):
        level = director.make_level(number)
        items = ", ".join(cls.__name__ for cls, _, _ in level.items) or "-"
        rows.append((number, path.name, level.title, level.world.NAME, len(level.monsters),
                     f"x{level.difficulty:.2f}", items))
    return rows


class DataLevelDirector:
    """Every level is the one described by `data` (the tutorial's training level)."""

    def __init__(self, data, worlds, where):
        self.data = data
        self.worlds = dict(worlds)
        self.where = where

    def make_level(self, number):
        return level_from_data(self.data, number, self.worlds, LevelBuilder(), self.where,
                               default_title="Training")


def load_tutorial(path, worlds):
    """The tutorial file: its scenario {title, steps} and the director of its own level."""
    path = Path(path)
    data = read_json(path)
    if "level" not in data or "steps" not in data:
        raise ContentError(f"{path.name}: a tutorial needs a level and steps")
    scenario = {"title": data.get("title", "Tutorial"), "steps": data["steps"]}
    return scenario, DataLevelDirector(data["level"], worlds, f"{path.name} (level)")


def load_content(root):
    """The worlds and the level director of the game, from the folder `root`."""
    root = Path(root)
    worlds = load_worlds(root / "worlds")
    return list(worlds.values()), FileLevelDirector(root / "levels", worlds)
