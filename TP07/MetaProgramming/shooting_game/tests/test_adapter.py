"""TP6 - Adapter: a second player drives an existing monster (model/monster_player.py).

Target = Controllable, Adaptee = any Monster (not modified), Adapter = MonsterPlayer.
"""
from collections import defaultdict
from pathlib import Path

import pygame
import pytest

from model.abilities import Shooter
from model.controllable import Controllable
from model.game_model import GameModel
from model.monster import Monster
from model.monster_player import MonsterPlayer
from model.monster_types import MONSTER_TYPES, ImmobileMonster
from model.new_monsters import Zombie, Dragon, Robot
from model.player import Player
from model.space_monsters import Alien, Ufo
from settings import WINDOW_WIDTH, HEIGHT
from view.game_view import GameView
from controller.keyboard_controller import KeyboardController

ROOT = Path(__file__).resolve().parent.parent
ALL_MONSTERS = [*MONSTER_TYPES, Zombie, Dragon, Robot, Alien, Ufo]
MOVING = [m for m in ALL_MONSTERS if not issubclass(m, ImmobileMonster)]
DT = 1 / 60


def make(cls, board, target, x=None, y=None):
    x = board.rect.centerx if x is None else x
    y = board.rect.centery - 100 if y is None else y
    if issubclass(cls, Shooter):
        return cls(x, y, target, board)
    return cls(x, y, target)


def run(obj, seconds):
    for _ in range(round(seconds / DT)):
        obj.update(DT)


def keys(*pressed):
    state = defaultdict(bool)
    for key in pressed:
        state[key] = True
    return state


def only_monster(model, cls=Zombie, dy=-250):
    """Leave a single monster of type `cls` on the board, above the wizard."""
    for m in list(model.monsters):
        m.kill()
    p = model.player.pos
    monster = make(cls, model.board, model.player, p.x, p.y + dy)
    model.add_monster(monster)
    return monster


# --- The pattern itself --------------------------------------------------------

def test_the_wizard_and_the_adapter_have_the_same_interface(board, player):
    assert isinstance(player, Controllable)
    assert isinstance(MonsterPlayer(board, Zombie(0, 0, player)), Controllable)


def test_monsters_are_not_modified():
    """The adaptee does not know the adapter: no Monster class implements Controllable."""
    assert not any(issubclass(cls, Controllable) for cls in ALL_MONSTERS)
    for name in ("monster.py", "monster_types.py", "new_monsters.py", "space_monsters.py"):
        source = (ROOT / "model" / name).read_text(encoding="utf-8")
        assert "Controllable" not in source and "MonsterPlayer" not in source


@pytest.mark.parametrize("cls", MOVING, ids=lambda c: c.__name__)
def test_every_monster_type_can_be_driven(board, player, cls):
    monster = make(cls, board, player)
    p2 = MonsterPlayer(board, monster)
    start = pygame.Vector2(monster.pos)
    p2.steer((1, 0))                                   # player 2 goes right
    run(p2, 0.5)
    assert monster.pos.x > start.x + 10


@pytest.mark.parametrize("cls", MOVING, ids=lambda c: c.__name__)
def test_without_a_key_the_driven_monster_stays(board, player, cls):
    monster = make(cls, board, player)
    p2 = MonsterPlayer(board, monster)
    start = pygame.Vector2(monster.pos)
    run(p2, 1.0)                                       # it no longer chases the wizard
    assert monster.pos.distance_to(start) < 2


def test_the_monster_keeps_its_own_way_of_moving(board, player):
    """The robot still moves along one axis at a time, even driven by player 2."""
    robot = Robot(board.rect.centerx, board.rect.centery, player)
    p2 = MonsterPlayer(board, robot)
    p2.steer((1, 1))
    start = pygame.Vector2(robot.pos)
    p2.update(DT)
    moved = robot.pos - start
    assert (moved.x == 0) != (moved.y == 0)


@pytest.mark.parametrize("cls", [Dragon, Ufo], ids=lambda c: c.__name__)
def test_a_shooting_monster_fires_where_it_faces(board, player, cls):
    monster = make(cls, board, player)
    p2 = MonsterPlayer(board, monster)
    p2.steer((1, 0))
    p2.update(DT)
    p2.steer((0, 0))
    run(p2, cls.FIRE_COOLDOWN)                         # its own reload time
    shots = p2.attack()
    assert len(shots) == 1
    assert shots[0].direction.x > 0.99                 # to the right, not at the wizard
    assert p2.attack() == []                           # then it reloads


def test_a_monster_that_cannot_shoot_charges(board, player):
    zombie = Zombie(board.rect.centerx, board.rect.centery, player)
    p2 = MonsterPlayer(board, zombie)
    assert p2.attack() == [] and p2.is_charging
    assert zombie.speed == Zombie.SPEED * MonsterPlayer.CHARGE_SPEED
    run(p2, MonsterPlayer.CHARGE_TIME + 0.05)
    assert not p2.is_charging and zombie.speed == Zombie.SPEED


def test_released_monster_chases_the_wizard_again(board, player):
    monster = Monster(player.pos.x, player.pos.y - 300, player)
    p2 = MonsterPlayer(board, monster)
    assert monster.target is not player
    p2.release()
    assert monster.target is player


# --- In the game ---------------------------------------------------------------

def test_single_player_by_default():
    model = GameModel()
    assert not model.has_second_player and model.info()["Player 2"] == "M to join"


def test_m_gives_a_monster_to_player_2():
    model = GameModel()
    KeyboardController(model).handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m))
    p2 = model.second_player
    assert model.has_second_player and p2.monster in model.monsters
    assert p2.monster not in model.objects             # the computer no longer moves it
    assert p2.name in model.info()["Player 2"]


def test_m_again_takes_the_next_monster_and_frees_the_previous_one():
    model = GameModel()
    model.join_second_player()
    first = model.second_player.monster
    model.join_second_player()
    assert model.second_player.monster is not first
    assert first in model.objects and first.target is model.player


def test_l_gives_the_monster_back_to_the_computer():
    model = GameModel()
    model.join_second_player()
    monster = model.second_player.monster
    KeyboardController(model).handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_l))
    assert not model.has_second_player
    assert monster in model.objects and monster.target is model.player


def test_two_players_share_the_keyboard():
    model = GameModel()
    model.join_second_player()
    controller = KeyboardController(model)
    controller.handle_keys(keys(pygame.K_d, pygame.K_SPACE, pygame.K_UP, pygame.K_RETURN))
    assert model.player.direction == pygame.Vector2(1, 0) and model.player.trigger_pressed
    assert model.second_player.direction == pygame.Vector2(0, -1)
    assert model.second_player.trigger_pressed


def test_arrows_still_move_the_wizard_in_single_player_mode():
    model = GameModel()
    KeyboardController(model).handle_keys(keys(pygame.K_LEFT))
    assert model.player.direction == pygame.Vector2(-1, 0)


def test_player_2_scores_by_hurting_the_wizard():
    model = GameModel()
    zombie = only_monster(model, Zombie, dy=-60)
    model.join_second_player()
    assert model.second_player.monster is zombie
    model.move_second_player((0, 1))                   # down, onto the wizard
    for _ in range(120):
        model.update(DT)
        if model.second_player.score:
            break
    assert model.second_player.score == Zombie.CONTACT_DAMAGE
    assert model.player.health == model.player.max_health - Zombie.CONTACT_DAMAGE


def test_player_2_shots_hurt_the_wizard():
    model = GameModel()
    only_monster(model, Dragon, dy=-250)
    model.join_second_player()
    model.move_second_player((0, 1))                   # face the wizard
    model.update(DT)
    model.move_second_player((0, 0))
    model.set_second_trigger(True)
    for _ in range(300):
        model.update(DT)
        if model.second_player.score:
            break
    assert model.second_player.score > 0


def test_the_driven_monster_does_not_shoot_by_itself():
    model = GameModel()
    only_monster(model, Dragon, dy=-250)
    model.join_second_player()
    for _ in range(300):                               # 5 s, more than its reload time
        model.update(DT)
    assert len(model.enemy_bolts) == 0


def test_player_2_takes_another_monster_when_theirs_is_defeated():
    model = GameModel()
    model.goal = 999                                   # no level change during the test
    zombie = only_monster(model, Zombie, dy=-200)
    model.join_second_player()
    zombie.take_damage(zombie.max_health - 1)          # one bolt is enough
    model.set_trigger(True)                            # the wizard fires upwards
    for _ in range(120):
        model.update(DT)
        if not zombie.alive():
            break
    assert not zombie.alive() and model.score == Zombie.POINTS
    assert model.has_second_player and model.second_player.is_alive
    assert model.second_player.monster is not zombie


def test_player_2_drives_a_monster_of_the_next_level():
    model = GameModel()
    model.join_second_player()
    model.next_level()                                 # level 2: space world
    p2 = model.second_player
    assert p2.is_alive and p2.monster in model.monsters
    assert type(p2.monster) in (Robot, Alien, Ufo)


def test_restart_keeps_the_two_player_mode():
    model = GameModel()
    model.join_second_player()
    model.player.take_damage(model.player.max_health)
    model.update(DT)
    model.restart()
    assert model.has_second_player and model.second_player.is_alive


def test_the_view_marks_both_players_without_changing_the_model():
    model = GameModel()
    model.join_second_player()
    view = GameView(model, screen=pygame.Surface((WINDOW_WIDTH, HEIGHT)))
    before = (pygame.Vector2(model.second_player.pos), model.score)
    view.draw(view.screen)
    assert (model.second_player.pos, model.score) == before
