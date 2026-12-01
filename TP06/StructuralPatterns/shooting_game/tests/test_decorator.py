"""TP6 - Decorator: temporary abilities of the wizard (model/powers.py, model/power_ups.py).

Component = Powers, concrete component = NormalPowers, decorator = PowerDecorator,
concrete decorators = Invincible, Fast, Strong. A power-up adds one decorator for one minute.
"""
import pygame
import pytest

from model.events import REWARD
from model.game_model import GameModel
from model.monster import Monster
from model.new_monsters import Zombie
from model.power_ups import PowerUp, Star, SpeedBoots, Sword, POWER_UPS
from model.powers import (Powers, NormalPowers, PowerDecorator, Invincible, Fast, Strong,
                          ABILITY_TIME)
from settings import PLAYER_SPEED, WINDOW_WIDTH, HEIGHT
from view.game_view import GameView
from view.theme import ThemeLibrary

DT = 1 / 60


def wait(obj, seconds, step=0.5):
    for _ in range(round(seconds / step)):
        obj.update(step)


def clear(model):
    for obj in list(model.monsters) + list(model.rewards):
        obj.kill()


# --- The pattern itself --------------------------------------------------------

def test_decorators_have_the_same_interface_as_the_powers_they_wrap():
    normal = NormalPowers()
    decorated = Invincible(normal)
    assert isinstance(decorated, Powers) and isinstance(decorated, PowerDecorator)
    assert decorated.inner is normal


def test_without_decorator_nothing_changes():
    powers = NormalPowers()
    assert (powers.damage_taken(10), powers.speed(300), powers.shot_damage(10)) == (10, 300, 10)
    assert powers.active() == []


@pytest.mark.parametrize("decorator, question, expected", [
    (Invincible, lambda p: p.damage_taken(10), 0),
    (Fast, lambda p: p.speed(300), 450),
    (Strong, lambda p: p.shot_damage(10), 20),
])
def test_each_decorator_changes_one_thing_only(decorator, question, expected):
    powers = decorator(NormalPowers())
    assert question(powers) == expected
    others = {"damage": powers.damage_taken(10), "speed": powers.speed(300), "shot": powers.shot_damage(10)}
    assert sum(v != n for v, n in zip(others.values(), (10, 300, 10))) == 1


def test_abilities_add_up():
    powers = Strong(Fast(Invincible(NormalPowers())))
    assert powers.damage_taken(50) == 0 and powers.speed(300) == 450 and powers.shot_damage(10) == 20
    assert [name for name, _ in powers.active()] == ["Invincible", "Fast", "Strong"]


def test_two_strength_decorators_multiply():
    assert Strong(Strong(NormalPowers())).shot_damage(10) == 40


def test_each_ability_lasts_one_minute_then_removes_itself():
    powers = Invincible(NormalPowers())
    powers = powers.update(30)
    powers = Fast(powers)                            # 30 s later: boots
    powers = powers.update(31)                       # the star's minute is over
    assert [name for name, _ in powers.active()] == ["Fast"]
    assert powers.damage_taken(10) == 10 and powers.speed(300) == 450
    powers = powers.update(30)                       # the boots' minute is over too
    assert isinstance(powers, NormalPowers)


def test_a_new_ability_is_only_a_new_decorator():
    """Open/closed: nothing else is modified to add an ability."""
    class HalfDamage(PowerDecorator):
        NAME = "Armour"

        def damage_taken(self, amount):
            return self.inner.damage_taken(amount) // 2

    class Armour(PowerUp):
        KIND = "armour"
        POWER = HalfDamage

    model = GameModel()
    Armour(0, 0).apply(model.player)
    model.hurt_player(20)
    assert model.player.health == model.player.max_health - 10
    assert model.info()["Powers"] == "Armour 60s"


# --- The wizard ----------------------------------------------------------------

def test_invincible_wizard_takes_no_damage_for_one_minute(player):
    player.gain(Invincible)
    assert player.is_invincible and not player.hit(30)
    assert player.health == player.max_health
    wait(player, ABILITY_TIME)
    assert not player.is_invincible and player.hit(30)
    assert player.health == player.max_health - 30


def test_fast_wizard_runs_further(player):
    player.gain(SpeedBoots.POWER)
    start = pygame.Vector2(player.pos)
    player.direction = pygame.Vector2(1, 0)
    for _ in range(30):                              # 0.5 s
        player.update(DT)
    assert player.speed == PLAYER_SPEED * Fast.FACTOR
    assert player.pos.x - start.x == pytest.approx(PLAYER_SPEED * 1.5 * 0.5, abs=2)


def test_strong_wizard_shots_do_double_damage(player):
    normal = player.shoot().damage
    player.gain(Strong)
    wait(player, 1)                                  # reload
    assert player.shoot().damage == 2 * normal


def test_the_same_power_up_again_gives_a_new_minute(player):
    player.gain(Invincible)
    wait(player, 40)
    player.gain(Invincible)
    assert player.active_powers == [("Invincible", ABILITY_TIME)]


# --- In the game ---------------------------------------------------------------

@pytest.mark.parametrize("item, power", [(Star, "Invincible"), (SpeedBoots, "Fast"), (Sword, "Strong")])
def test_picking_up_a_power_up(item, power):
    model = GameModel()
    clear(model)
    model.drop_power_up(model.player.pos, item)      # right under the wizard
    model.update(DT)
    assert not model.rewards
    assert [name for name, _ in model.player.active_powers] == [power]
    assert model.info()["Powers"] == f"{power} 60s"
    assert REWARD in [e.kind for e in model.pop_events()]


def test_no_power_at_the_start():
    assert GameModel().info()["Powers"] == "none"


def test_monsters_cannot_hurt_an_invincible_wizard_and_player_2_does_not_score():
    model = GameModel()
    clear(model)
    zombie = Zombie(model.player.pos.x, model.player.pos.y - 60, model.player)
    model.add_monster(zombie)
    model.join_second_player()
    model.player.gain(Invincible)
    model.move_second_player((0, 1))
    for _ in range(180):
        model.update(DT)
    assert model.player.health == model.player.max_health
    assert model.second_player.score == 0


def test_a_defeated_monster_can_leave_a_power_up():
    model = GameModel()
    model.goal = 999
    clear(model)
    model.reward_chance, model.power_up_chance = 0.0, 1.0
    target = Monster(model.player.pos.x, model.player.pos.y - 250, model.player)
    target.speed = 0
    model.add_monster(target)
    model.set_trigger(True)
    for _ in range(240):
        model.update(DT)
        if any(isinstance(r, PowerUp) for r in model.rewards):
            break
    assert any(isinstance(r, PowerUp) for r in model.rewards)


def test_a_power_up_left_by_the_monster_that_ends_the_level_stays_on_the_board():
    """Killing a monster often reaches the level goal: the new level must not erase
    the power-up it has just left (the world's potions and cells are removed)."""
    model = GameModel()
    clear(model)
    model.reward_chance, model.power_up_chance = 0.0, 1.0
    target = Zombie(model.player.pos.x, model.player.pos.y - 250, model.player)   # 2 points
    target.speed = 0
    model.add_monster(target)
    model.set_trigger(True)
    for _ in range(300):
        model.update(DT)
        if model.level == 2:
            break
    assert model.level == 2
    assert any(isinstance(r, PowerUp) for r in model.rewards)


def test_abilities_go_on_in_the_next_level_but_not_in_a_new_game():
    model = GameModel()
    model.player.gain(Fast)
    model.next_level()
    assert model.player.active_powers[0][0] == "Fast"
    model.player.take_damage(model.player.max_health)
    model.update(DT)
    model.restart()
    assert model.player.active_powers == []


@pytest.mark.parametrize("theme", ThemeLibrary().themes, ids=lambda t: t.name)
def test_every_theme_has_a_picture_for_each_power_up(theme):
    for item in POWER_UPS:
        assert theme.image_path(item.KIND).exists()


def test_the_view_shows_the_abilities_without_changing_the_model():
    model = GameModel()
    model.player.gain(Invincible)
    model.player.gain(Fast)
    view = GameView(model, screen=pygame.Surface((WINDOW_WIDTH, HEIGHT)))
    before = model.player.active_powers
    view.draw(view.screen)
    assert model.player.active_powers == before
