# Wizard vs Monsters

A 2D shooting game written in Python with Pygame, developed as the semester project of the
**MTI — Methods & Technologies of Implementation** module (Master 1 GSI, University of Bouira).

The wizard must survive in an arena while monsters chase him, shoot at him or hide behind shields.
He defends himself with two weapons: a magic wand and a fire staff.

## Versions

| Version | Workshop | What was added |
|---|---|---|
| 1.0 | TP2 | Wizard, monsters, magic bolts, collisions, score, tests |
| 2.0 | TP3 | SOLID: health component, 7 monster types, abilities, resistances, 2 weapons |
| 3.0 | TP4 | MVC architecture, resource folders, themes, sounds, information panel, a second game |
| 4.0 | TP5 | Design patterns: Factory Method (monsters on demand), Abstract Factory (fantasy and space worlds), Builder (levels) |
| 5.0 | TP6 | Structural patterns: Adapter (a second player drives a monster), Decorator (temporary abilities), Composite (copies of the wizard) |
| 6.0 | TP7 | Reflection: worlds and levels read from files; new levels added as files; tutorial demo read from a file |

## Run

```bash
cd shooting_game
pip install -r requirements.txt
python main.py            # Wizard vs Monsters
python main_crystal.py    # Crystal Hunt (same View and Controller, another Model)
python -m pytest          # 459 automated tests
```

## Controls

| Key | Action |
|---|---|
| Arrow keys / Z Q S D | Move |
| Space (hold) | Fire |
| M | Player 2 takes a monster (press again: the next monster) |
| L | Player 2 leaves (single player again) |
| Two players | Wizard: Z Q S D + Space — Monster: arrow keys + Enter (or Right Ctrl) |
| 1 / 2 / Tab | Choose the weapon |
| 3 / 4 / 5 | Summon one of the three monsters of the current world |
| P | Pause / resume |
| T | Change the theme (pictures, background, colours, sounds) |
| R | Play again after a game over |
| Esc | Quit |

## Architecture (MVC)

```
shooting_game/
├── main.py              # builds Model + View + Controller and runs the loop
├── main_crystal.py      # second game: new Model, same View and Controller
├── settings.py          # sizes, speeds, damage... (no file names)
├── model/               # M - state and rules only: no image, no drawing, no keyboard
│   ├── game_interface.py    # what any game model offers to the view and controller
│   ├── game_model.py        # rules of Wizard vs Monsters, events, info for the panel
│   ├── player.py, monster.py, monster_types.py, abilities.py
│   ├── bullet.py, enemy_bolt.py, weapons.py, damage.py
│   └── game_object.py, character.py, health.py, board.py, events.py
├── view/                # V - everything the player sees and hears
│   ├── game_view.py         # draws the model, turns events into effects and sounds
│   ├── theme.py, images.py, sound_player.py
│   └── board_view.py, info_panel.py, health_bar.py, shield_view.py, damage_text.py, game_over_view.py
├── controller/          # C - keyboard -> commands for the model
│   └── keyboard_controller.py
├── crystal_hunt/        # the model of the second game
├── assets/
│   ├── player/  monsters/  bullets/  items/  backgrounds/  sounds/
│   ├── themes/              # dungeon.json, forest.json  (Wizard vs Monsters)
│   └── themes_crystal/      # cave.json, meadow.json     (Crystal Hunt)
└── tests/
```

**Changing the look of the game** needs no Python code: a theme file (`assets/themes/*.json`)
says which picture each object uses (by its `KIND`), which background and colours the arena has,
and which sound each event makes. Add a JSON file and its pictures, and **T** will show it.

## Design patterns (TP5)

| Pattern | Where | What it does in the game |
|---|---|---|
| Factory Method | `model/spawners.py` | Each spawner's `create_monster()` decides which monster is created (Zombie, Dragon, Robot, Alien, UFO...). Keys 3/4/5 create monsters on demand. |
| Abstract Factory | `model/worlds.py` | `FantasyWorld` and `SpaceWorld` each create a family that belongs together: monsters, weapons and rewards. |
| Builder | `model/level_builder.py` | `LevelBuilder` builds a level step by step (world, background, monsters and their positions, weapons, rewards, difficulty, goal); `LevelDirector` makes each level harder. |

A new level starts every 2 points; it alternates between the fantasy and the space world,
with one more monster and +15 % monster speed and health each time.

## Structural design patterns (TP6)

| Pattern | Where | What it does in the game |
|---|---|---|
| Adapter | `model/controllable.py`, `model/monster_player.py` | `Controllable` is what the game expects from a character driven by a human (the wizard implements it). `MonsterPlayer` adapts any existing monster to it, so a second player can drive a Zombie, a Dragon, a Robot, an Alien or a UFO **without any change to the Monster classes**. The monster keeps its own way of moving; a monster that can shoot fires where it faces, the others charge. Player 2 scores the damage done to the wizard and takes another monster when theirs is defeated. |
| Decorator | `model/powers.py`, `model/power_ups.py` | A defeated monster leaves a power-up one time in two, each kind in turn (mirror first): a **star** (invincible), **boots** (1.5 x faster) or a **sword** (double damage). Each one wraps the wizard's `Powers` in one more decorator (`Invincible`, `Fast`, `Strong`) for one minute. Abilities add up, each one ends on its own, and a new ability is just a new decorator. A coloured glow around the wizard shows each active ability. |
| Composite | `model/team.py` | A **mirror** power-up makes 2 copies of the wizard appear beside him for one minute (6 at most). `PlayerGroup` holds the wizard and groups of copies (a group inside a group) and is driven exactly like a single wizard: the game always calls `team.steer()`, `team.attack()`, `team.update()`. Each copy (`WizardCopy`) can also be handled on its own: it has its own health, can be hit, picks up rewards for the wizard and disappears alone. |

The three structural patterns share one interface, `Controllable` (`model/controllable.py`):
the Adapter makes a monster `Controllable`, the Composite groups `Controllable`s, and the
Decorator changes the wizard's powers without changing the `Player` class.

## Reflection: content read from files (TP7)

The worlds and the levels are not written in the code any more: they are files of the
`content` folder, and their objects are created by **reflection** while the game runs.

| File | What it describes |
|---|---|
| `content/worlds/<name>.json` | a world: its monsters (by kind), its two weapons and its reward, written as class names such as `model.new_monsters.Dragon` |
| `content/levels/<file>.json` | a level, read when it starts: title, world, background, monsters and their positions (with optional `set` to change attributes, e.g. `{"speed": 60}`), rewards, items (any reward class, e.g. a power-up), weapons, difficulty and goal |

- `model/reflection.py` — `load_class()` (importlib + getattr + issubclass), `create()` (gives the constructor only the parameters it declares, read with `inspect.signature`), `apply_settings()` (hasattr / setattr, or calls a method).
- `model/content.py` — `DataWorld` (Abstract Factory built from data) and `level_from_data()` (the LevelBuilder fed with a level's data). The model never reads a file.
- `loader/content_files.py` — reads the files; `FileLevelDirector` takes the level files in the order of their names, then goes on with the usual recipe.
- `python main.py --level 3` starts directly at level 3; `python main.py --levels` lists the levels found in `content/levels`.

**Adding a level** = adding a file in `content/levels` (the files are played in the order of their
names). Levels 5 ("Dragon's Lair": a boss dragon made 3 times stronger by its file) and 6
("UFO Armada": its own weapons) were added this way, without changing any line of code.

**Tutorial demo.** `content/tutorial.json` holds a small training level and a scenario: a list of
steps such as `{"say": "Hold Space to fire"}`, `{"do": "move_player", "args": [[1, 0]], "for": 0.8}`.
When the game starts, `controller/tutorial_player.py` (a controller like the keyboard) plays it as a
demo: each `"do"` is a command of the model found by its name (`getattr`), and its arguments are
checked with `inspect.signature` before the demo starts; only the commands of `GameModelInterface`
are allowed. **Enter** skips the demo, then the game starts. `python main.py --no-demo` plays at once.

