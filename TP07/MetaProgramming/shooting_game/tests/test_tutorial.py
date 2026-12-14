"""TP7 - Reflection, step 3: the tutorial scenario is read from a file and played as a
Demo when the game starts (content/tutorial.json, controller/tutorial_player.py)."""
import json

import pygame
import pytest

from controller.tutorial_player import TutorialPlayer, commands
from loader.content_files import load_content, load_tutorial
from model.game_interface import GameModelInterface
from model.game_model import GameModel
from model.new_monsters import Zombie
from model.power_ups import Star
from model.reflection import ContentError
from settings import CONTENT_DIR, WINDOW_WIDTH, HEIGHT
from view.game_view import GameView
import main

TUTORIAL = CONTENT_DIR / "tutorial.json"
DT = 1 / 60


@pytest.fixture
def worlds():
    return load_content(CONTENT_DIR)[1].worlds


def demo_with(worlds, steps):
    scenario, training = load_tutorial(TUTORIAL, worlds)
    model = GameModel(worlds=list(worlds.values()), director=training)
    return TutorialPlayer(model, {"title": "Test", "steps": steps}, "test.json")


def play(demo, seconds=60):
    t = 0
    while not demo.finished and t < seconds:
        demo.advance(DT)
        demo.model.update(DT)
        t += DT
    return t


# --- The tutorial file -------------------------------------------------------------

def test_the_tutorial_file_has_its_own_level_and_its_scenario(worlds):
    demo = main.make_demo(worlds)
    data = json.loads(TUTORIAL.read_text(encoding="utf-8"))
    assert demo.title == "How to play" and len(demo.steps) == len(data["steps"])
    assert demo.model.plan.title == "Training Ground"
    targets = list(demo.model.monsters)
    assert len(targets) == 3 and all(isinstance(m, Zombie) and m.speed == 0 for m in targets)


def test_the_whole_demo_plays_by_itself(worlds):
    demo = main.make_demo(worlds)
    model = demo.model
    seen = set()
    t = 0
    while not demo.finished and t < 60:
        demo.advance(DT)
        model.update(DT)
        t += DT
        if model.message:
            seen.add(model.message[0])
        if model.has_second_player:
            seen.add("P2")
    assert demo.finished and 20 < t < 40                       # about 25 seconds
    assert "Hold Space to fire where you face" in seen and "P2" in seen
    assert model.player.is_invincible                          # the star was picked up
    assert len(model.copies) == 2                              # the mirror too
    assert model.player.weapon.NAME == "Fire staff"            # weapon 2
    assert not model.game_over and model.message is None       # the banner is gone


def test_the_commands_are_found_by_their_name(worlds):
    demo = demo_with(worlds, [{"do": "toggle_pause"}, {"say": "Paused", "for": 1}])
    demo.advance(DT)
    assert demo.model.paused and demo.model.message[0] == "Paused"


def test_only_the_commands_of_the_game_are_allowed():
    allowed = commands()
    assert {"move_player", "set_trigger", "switch_weapon", "summon", "drop_item",
            "join_second_player", "show_message"} <= allowed
    assert all(hasattr(GameModelInterface, name) for name in allowed)
    assert not {"reset", "hurt_player", "update", "restart", "_message"} & allowed


@pytest.mark.parametrize("step, message", [
    ({"do": "explode"}, "'explode' is not a command"),
    ({"do": "hurt_player", "args": [100]}, "'hurt_player' is not a command"),
    ({"do": "move_player", "args": [[1, 0], 2, 3]}, "wrong arguments for move_player"),
    ({"do": "summon"}, "wrong arguments for summon"),
    ({"say": "Hi", "wait": 2}, "unknown key"),
])
def test_a_wrong_step_is_refused_before_the_demo_starts(worlds, step, message):
    with pytest.raises(ContentError, match="test.json, step 2") as error:
        demo_with(worlds, [{"say": "ok"}, step])
    assert message in str(error.value)


def test_an_item_is_created_from_its_name(worlds):
    demo = demo_with(worlds, [{"do": "drop_item", "args": ["model.power_ups.Star", -100, 0]}])
    demo.advance(DT)
    star = next(r for r in demo.model.rewards if isinstance(r, Star))
    assert star.pos.x == demo.model.player.pos.x - 100
    with pytest.raises(ContentError, match="no class 'Moon'"):
        demo.model.drop_item("model.power_ups.Moon")


def test_enter_skips_the_demo_and_escape_quits(worlds):
    demo = demo_with(worlds, [{"say": "Long", "for": 100}])
    demo.advance(DT)
    demo.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert demo.finished and demo.running and demo.model.message is None
    demo.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
    assert not demo.running


def test_the_view_shows_the_explanation_without_changing_the_model(worlds):
    demo = demo_with(worlds, [{"say": "Move with the arrows", "for": 5}])
    demo.advance(DT)
    view = GameView(demo.model, screen=pygame.Surface((WINDOW_WIDTH, HEIGHT)))
    view.draw(view.screen)
    assert demo.model.message == ("Move with the arrows", "DEMO 1/1 · Test · Enter: play now")


def test_the_game_starts_with_the_demo_unless_asked_not_to():
    source = (CONTENT_DIR.parent / "main.py").read_text(encoding="utf-8")
    assert "--no-demo" in source and "make_demo(director.worlds)" in source
    assert "view.show(model)" in source                        # after the demo: the game


def test_new_copies_take_the_current_orders_of_the_team(worlds):
    game = GameModel(worlds=list(worlds.values()), director=load_content(CONTENT_DIR)[1])
    game.move_player((1, 0))
    game.set_trigger(True)
    game.duplicate_player()
    assert all(c.direction == pygame.Vector2(1, 0) and c.trigger_pressed for c in game.copies)
