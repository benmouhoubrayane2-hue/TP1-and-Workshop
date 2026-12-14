"""TP6 - Composite: copies of the wizard that move and shoot together (model/team.py).

Component = Controllable, leaves = Player and WizardCopy, composite = PlayerGroup.
"""
import pygame
import pytest

from model.controllable import Controllable
from model.game_model import GameModel, MAX_COPIES
from model.monster import Monster
from model.power_ups import Mirror, POWER_UPS
from model.rewards import HealthPotion
from model.team import PlayerGroup, WizardCopy
from model.weapons import FireStaff, LaserGun
from settings import WINDOW_WIDTH, HEIGHT
from view.game_view import GameView

DT = 1 / 60


def clear(model):
    for obj in list(model.monsters) + list(model.rewards):
        obj.kill()


def mirror_game():
    """A game where the wizard has just picked up a mirror (2 copies)."""
    model = GameModel()
    clear(model)
    model.drop_power_up(model.player.pos, Mirror)
    model.update(DT)
    return model


# --- The pattern itself --------------------------------------------------------

def test_a_wizard_a_copy_and_a_group_have_the_same_interface(player):
    copy = WizardCopy(player)
    group = PlayerGroup(player, PlayerGroup(copy))
    assert all(isinstance(x, Controllable) for x in (player, copy, group))


def test_a_group_can_contain_groups(player):
    a, b, c = WizardCopy(player, (-100, 0)), WizardCopy(player, (100, 0)), WizardCopy(player, (0, 100))
    team = PlayerGroup(player, PlayerGroup(a, b), PlayerGroup(c))
    assert team.fighters() == [player, a, b, c]          # every individual character
    assert player.fighters() == [player]                 # a leaf is its own only fighter


def test_the_group_moves_everybody_the_same_way(player):
    copies = [WizardCopy(player, (-100, 0)), WizardCopy(player, (100, 0))]
    team = PlayerGroup(player, PlayerGroup(*copies))
    before = [pygame.Vector2(f.pos) for f in team.fighters()]
    team.steer((0, -1))
    for _ in range(30):
        team.update(DT)
    moves = [f.pos - b for f, b in zip(team.fighters(), before)]
    assert all(m.y < -100 and abs(m.x) < 1 for m in moves)
    assert all(m == moves[0] for m in moves)             # together


def test_the_group_shoots_one_projectile_per_wizard(player):
    team = PlayerGroup(player, PlayerGroup(WizardCopy(player, (-100, 0)), WizardCopy(player, (100, 0))))
    team.pull_trigger(True)
    assert team.trigger_pressed and all(f.trigger_pressed for f in team.fighters())
    shots = team.attack()
    assert len(shots) == 3 and len({s.pos.x for s in shots}) == 3
    assert team.attack() == []                           # each one reloads


def test_copies_last_one_minute_then_leave_the_group(player):
    copies = [WizardCopy(player, (-100, 0)), WizardCopy(player, (100, 0))]
    team = PlayerGroup(player, PlayerGroup(*copies))
    for _ in range(int(WizardCopy.LIFETIME / 0.5) + 1):
        team.update(0.5)
    assert team.fighters() == [player] and len(team.children) == 1


# --- In the game ---------------------------------------------------------------

def test_alone_the_team_is_the_wizard_himself():
    model = GameModel()
    assert model.team is model.player and model.info()["Copies"] == "none"


def test_a_mirror_makes_two_copies_for_one_minute():
    model = mirror_game()
    assert isinstance(model.team, PlayerGroup)
    assert len(model.copies) == 2 and model.team.fighters()[0] is model.player
    assert model.info()["Copies"] == "2  (60s)"
    for _ in range(int(WizardCopy.LIFETIME / DT) + 2):
        model.update(DT)
    assert len(model.copies) == 0 and model.team is model.player


def test_the_same_commands_drive_the_wizard_alone_or_with_copies():
    model = mirror_game()
    model.move_player((1, 0))
    model.set_trigger(True)
    starts = [pygame.Vector2(f.pos) for f in model.team.fighters()]
    model.update(DT)
    assert all(f.pos.x > s.x for f, s in zip(model.team.fighters(), starts))
    assert len(model.bullets) == 3


def test_a_second_mirror_adds_a_group_inside_the_group_up_to_the_limit():
    model = mirror_game()
    for _ in range(3):
        model.drop_power_up(model.player.pos, Mirror)
        model.update(DT)
    assert len(model.copies) == MAX_COPIES
    assert len([c for c in model.team.children if isinstance(c, PlayerGroup)]) == 3


def test_a_copy_can_be_hurt_and_disappear_on_its_own():
    model = mirror_game()
    copy = model.team.fighters()[1]
    model.hurt(copy, WizardCopy.MAX_HEALTH)
    model.update(DT)
    assert copy not in model.copies and copy not in model.team.fighters()
    assert len(model.copies) == 1 and model.player.health == model.player.max_health
    assert not model.game_over


def test_monsters_hurt_the_copy_they_touch():
    model = mirror_game()
    copy = model.team.fighters()[1]
    model.add_monster(Monster(copy.pos.x, copy.pos.y, model.player))
    model.update(DT)
    assert copy.health < WizardCopy.MAX_HEALTH
    assert model.player.health == model.player.max_health


def test_shots_of_the_copies_score_for_the_wizard():
    model = mirror_game()
    model.goal = 999
    copy = model.team.fighters()[1]
    target = Monster(copy.pos.x, copy.pos.y - 250, model.player)
    target.speed = 0
    model.add_monster(target)
    model.set_trigger(True)                    # the wizard's own bolts fly beside the monster
    for _ in range(120):
        model.update(DT)
        if not target.alive():
            break
    assert not target.alive() and model.score == Monster.POINTS


def test_a_copy_picks_up_a_reward_for_the_wizard():
    model = mirror_game()
    model.player.take_damage(50)
    copy = model.team.fighters()[1]
    potion = HealthPotion(copy.pos.x, copy.pos.y)
    model.rewards.add(potion)
    model.update(DT)
    assert not potion.alive() and model.player.health == 50 + HealthPotion.HEAL


def test_weapons_are_switched_for_the_whole_team_and_follow_the_world():
    model = mirror_game()
    model.switch_weapon(1)
    assert all(isinstance(f.weapon, FireStaff) for f in model.team.fighters())
    model.next_level()                         # space world: its weapons, copies still there
    assert len(model.copies) == 2
    assert all(isinstance(f.weapon, LaserGun) for f in model.team.fighters())


def test_a_new_game_has_no_copies():
    model = mirror_game()
    model.player.take_damage(model.player.max_health)
    model.update(DT)
    model.restart()
    assert model.team is model.player and not model.copies


def test_the_mirror_is_one_of_the_power_ups():
    """It is even the first one to drop: power-ups drop in turn, mirror first."""
    model = GameModel()
    clear(model)
    dropped = [type(model.drop_power_up(model.player.pos + pygame.Vector2(0, -300))) for _ in range(5)]
    assert dropped == POWER_UPS + [Mirror] and Mirror.COPIES == 2


def test_the_view_draws_the_copies_see_through_without_changing_the_model():
    model = mirror_game()
    view = GameView(model, screen=pygame.Surface((WINDOW_WIDTH, HEIGHT)))
    before = [tuple(f.pos) for f in model.team.fighters()]
    view.draw(view.screen)
    assert [tuple(f.pos) for f in model.team.fighters()] == before
    assert all(c in model.drawables() for c in model.copies)
