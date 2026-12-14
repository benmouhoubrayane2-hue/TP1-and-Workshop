"""TutorialPlayer: plays the tutorial scenario read from a file, as a Demo (Reflection).

The scenario is a list of steps:
    {"say": "Hold Space to fire"}                 shows an explanation over the game,
    {"do": "move_player", "args": [[1, 0]]}       calls a command of the model,
    {"for": 1.5}                                  waits before the next step.
A command is only TEXT in the file: getattr() finds the model's method of that name and
inspect.signature() checks its arguments BEFORE the demo starts. Only the commands that
the controller itself may give (the methods of GameModelInterface) are allowed.

It is a controller like KeyboardController: it gives the model the same orders a
player would give with the keyboard. Enter skips the demo, Esc quits.
"""
import inspect

import pygame

from model.game_interface import GameModelInterface
from model.reflection import ContentError

STEP_KEYS = {"say", "do", "args", "for"}
NOT_COMMANDS = {"update", "drawables", "info", "pop_events", "restart"}


def commands():
    """The names a scenario may call: the model commands declared by GameModelInterface."""
    return {name for name, member in inspect.getmembers(GameModelInterface, inspect.isfunction)
            if not name.startswith("_")} - NOT_COMMANDS


class TutorialPlayer:
    SKIP_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)

    def __init__(self, model, scenario, where="tutorial"):
        self.model = model
        self.title = scenario.get("title", "Tutorial")
        self.steps = self.check(scenario.get("steps", []), where)
        self.index = -1
        self.wait = 0.0
        self.text = ""
        self.running = True            # False: the window is closed
        self.finished = False          # True: the demo is over (or skipped)

    def check(self, steps, where):
        """Every step is checked before the demo starts (names and arguments)."""
        if not steps:
            raise ContentError(f"{where}: the scenario has no step")
        allowed = commands()
        for i, step in enumerate(steps, start=1):
            spot = f"{where}, step {i}"
            unknown = set(step) - STEP_KEYS
            if unknown:
                raise ContentError(f"{spot}: unknown key(s) {', '.join(sorted(unknown))}")
            if "do" in step:
                name = step["do"]
                if name not in allowed:
                    raise ContentError(f"{spot}: '{name}' is not a command of the game")
                method = getattr(self.model, name)
                try:
                    inspect.signature(method).bind(*step.get("args", []))
                except TypeError as error:
                    raise ContentError(f"{spot}: wrong arguments for {name} ({error})") from None
        return list(steps)

    # ------------------------------------------------------------ controller
    def handle_input(self):
        for event in pygame.event.get():
            self.handle_event(event)

    def handle_event(self, event):
        if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
            self.running = False
        elif event.type == pygame.KEYDOWN and event.key in self.SKIP_KEYS:
            self.finish()

    def advance(self, dt):
        """Called every frame: start the next steps when their time has come."""
        if self.finished:
            return
        self.wait -= dt
        while self.wait <= 0 and not self.finished:
            self.next_step()

    def next_step(self):
        self.index += 1
        if self.index >= len(self.steps):
            self.finish()
            return
        step = self.steps[self.index]
        self.text = step.get("say", self.text)
        self.model.show_message(self.text, f"DEMO {self.index + 1}/{len(self.steps)} · {self.title}"
                                           f" · Enter: play now")
        if "do" in step:
            getattr(self.model, step["do"])(*step.get("args", []))       # reflection
        self.wait += step.get("for", 0)

    def finish(self):
        self.finished = True
        self.model.show_message(None)
