"""GameModelInterface: what the View and the Controller need from ANY game model.

The view and the controller depend only on this abstraction (DIP). Any game whose
model implements it can reuse them unchanged - see crystal_hunt/ for a second game.
"""
from abc import ABC, abstractmethod


class GameModelInterface(ABC):
    """A game model must also have these attributes:
    board (with .rect), score, game_over (bool) and paused (bool)."""

    # ---- read by the view
    @abstractmethod
    def drawables(self):
        """Objects to draw, back to front. Each has .KIND and .rect
        (and optionally .health_ratio for a health bar)."""

    @abstractmethod
    def info(self):
        """Data for the information panel, e.g. {"Score": 3, "Health": (70, 100)}."""

    @abstractmethod
    def pop_events(self):
        """GameEvents that happened since the last call."""

    # ---- called by the controller
    @abstractmethod
    def move_player(self, direction): ...

    @abstractmethod
    def set_trigger(self, pressed): ...

    @abstractmethod
    def switch_weapon(self, index=None): ...

    @abstractmethod
    def toggle_pause(self): ...

    def summon(self, name):
        """Create a monster on demand. Optional: a game without spawners ignores it."""
        return False

    def summon_slot(self, number):
        """Create the monster number 0, 1 or 2 of the current world (keys 3, 4, 5). Optional."""
        return False

    def next_level(self):
        """Go to the next level (the model does it when the goal is reached). Optional."""

    # ---- second player (optional: a game without it ignores these commands)
    @property
    def has_second_player(self):
        return False

    def join_second_player(self):
        """A second player joins (or takes the next character). Optional."""
        return False

    def leave_second_player(self):
        """The second player leaves: single-player mode. Optional."""

    def move_second_player(self, direction):
        """Direction of the second player. Optional."""

    def set_second_trigger(self, pressed):
        """Fire key of the second player. Optional."""

    # ---- messages and items (optional: used by the tutorial)
    @property
    def message(self):
        """(text, note) shown over the game, or None."""
        return None

    def show_message(self, text, note=""):
        """Show a text over the game (e.g. the explanations of the tutorial). Optional."""

    def drop_item(self, type_name, dx=0, dy=0):
        """Put an item (a reward class given by its name) near the player. Optional."""
        return None

    @property
    def background_name(self):
        """Name of the arena picture chosen by the current level, or None."""
        return None

    @property
    def world_name(self):
        """Name of the current world (the view picks its themes from it), or None."""
        return None

    @abstractmethod
    def restart(self): ...

    # ---- called by the main loop
    @abstractmethod
    def update(self, dt): ...
