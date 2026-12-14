"""GameView: draws the model on the screen (the V of MVC).

It reads the model (positions, health, score, status) and the events of the last
frame, and turns them into pictures. It never changes the model and never reads
the keyboard.
"""
import pygame
from settings import WIDTH, HEIGHT, WINDOW_WIDTH, DEFAULT_THEME
from model.abilities import Shielded
from model.events import HIT
from view.theme import ThemeLibrary
from view.images import ImageLibrary
from view.sound_player import SoundPlayer
from view.board_view import BoardView
from view.health_bar import HealthBar
from view.shield_view import ShieldView
from view.damage_text import DamageText
from view.game_over_view import GameOverView
from view.info_panel import InfoPanel

P1_COLOR = (120, 200, 255)
P2_COLOR = (255, 150, 40)
POWER_COLORS = {"Invincible": (255, 210, 60), "Fast": (90, 200, 255), "Strong": (240, 80, 60)}


class GameView:

    def __init__(self, model, screen=None, themes=None):
        self.model = model
        self.screen = screen or pygame.display.set_mode((WINDOW_WIDTH, HEIGHT))
        self.themes = themes or ThemeLibrary(first=DEFAULT_THEME)
        self.images = ImageLibrary(self.theme)
        self.sounds = SoundPlayer(self.theme)
        self.health_bar = HealthBar()
        self.shield_view = ShieldView()
        self.game_over_view = GameOverView()
        self.info_panel = InfoPanel((WIDTH, 0, WINDOW_WIDTH - WIDTH, HEIGHT))   # right of the arena
        self.pause_font = pygame.font.Font(None, 72)
        self.tag_font = pygame.font.Font(None, 26)
        self.message_font = pygame.font.Font(None, 34)
        self.note_font = pygame.font.Font(None, 22)
        self.damage_texts = []
        self._board_view = None
        self._caption = None
        self._time = 0.0
        self._world = None                     # used to make the wizard blink

    def show(self, model):
        """Draw another model from now on (the demo's model, then the game's)."""
        self.model = model
        self._world = None
        self.damage_texts = []

    # ----------------------------------------------------------------- themes
    @property
    def theme(self):
        return self.themes.current

    def next_theme(self):
        """Change the whole look (pictures, background, colours, sounds).
        Only the view changes: the model does not even know it happened."""
        self.use_theme(self.themes.next())

    def follow_world(self):
        """When a new level starts, use the theme of its world and background
        (T can still change it during the level)."""
        world = getattr(self.model, "world_name", None)
        background = getattr(self.model, "background_name", None)
        level = getattr(self.model, "level", None)
        if (world, background, level) != self._world:
            self._world = (world, background, level)
            if world is not None:
                self.themes.select_world(world)
                if background:
                    self.themes.select_name(background)
                self.use_theme(self.themes.current)

    def use_theme(self, theme):
        self.images.set_theme(theme)
        self.sounds.set_theme(theme)
        self._board_view = None

    # ------------------------------------------------------------- per frame
    def render(self, dt=0.0):
        """Show the events of the frame, draw everything, then display the frame."""
        self._time += dt
        self.follow_world()
        for event in self.model.pop_events():
            self.on_event(event)
        for text in self.damage_texts:
            text.update(dt)
        self.damage_texts = [t for t in self.damage_texts if t.alive]
        self.draw(self.screen)
        self.update_caption()
        pygame.display.flip()

    def on_event(self, event):
        """Turn a model event into something visible and audible."""
        self.sounds.play(event)
        if event.kind == HIT:
            self.damage_texts.append(DamageText(event.pos.x, event.pos.y - 24, event.value, event.base))

    # --------------------------------------------------------------- drawing
    def draw(self, surface):
        model = self.model
        self.follow_world()
        surface.fill(self.theme.background_color)
        self.board_view().draw(surface)

        objects = model.drawables()            # any model: it only gives KIND + rect (+ health)
        self.draw_powers(surface)              # glow behind the wizard while he has abilities
        for obj in objects:
            fading = getattr(obj, "time_left", 99) < 2                 # a reward about to vanish
            blinking = (getattr(obj, "is_invulnerable", False) or fading) and int(self._time * 10) % 2
            if not blinking:                    # the wizard blinks after a hit
                self.draw_object(surface, obj)
        for obj in objects:
            if hasattr(obj, "health_ratio"):
                self.health_bar.draw(surface, obj)
            if isinstance(obj, Shielded):
                self.shield_view.draw(surface, obj)
        self.draw_players(surface)
        for text in self.damage_texts:
            text.draw(surface)

        arena = surface.subsurface((0, 0, min(WIDTH, surface.get_width()), min(HEIGHT, surface.get_height())))
        message = getattr(model, "message", None)
        if message:
            self.draw_message(arena, *message)
        if model.game_over:
            self.game_over_view.draw(arena, model.score)
        elif model.paused:
            self.draw_paused(arena)
        if surface.get_width() >= WINDOW_WIDTH:
            self.info_panel.draw(surface, model.info(), self.theme, self.theme.title)

    def draw_powers(self, surface):
        """One coloured glow per active ability (gold = invincible, blue = fast, red = strong).
        It blinks during the last 5 seconds."""
        wizard = getattr(self.model, "player", None)
        powers = getattr(wizard, "active_powers", [])
        if not powers:
            return
        centre = wizard.rect.center
        radius = max(wizard.rect.size) // 2 + 10
        pulse = 3 * abs(((self._time * 4) % 2) - 1)            # 0..3 px, back and forth
        for i, (name, left) in enumerate(reversed(powers)):
            if left < 5 and int(self._time * 8) % 2:
                continue
            color = POWER_COLORS.get(name, (255, 255, 255))
            r = int(radius + 8 * i + pulse)
            glow = pygame.Surface((2 * r + 4, 2 * r + 4), pygame.SRCALPHA)
            pygame.draw.circle(glow, (*color, 45), (r + 2, r + 2), r)
            pygame.draw.circle(glow, (*color, 220), (r + 2, r + 2), r, 3)
            surface.blit(glow, glow.get_rect(center=centre))

    def draw_players(self, surface):
        """Two-player mode: a "P1" tag on the wizard, and a ring, a "P2" tag and an arrow
        (where it faces, i.e. where it shoots or charges) on the monster player 2 drives."""
        p2 = getattr(self.model, "second_player", None)
        if p2 is None or not p2.is_alive:
            return
        wizard = getattr(self.model, "player", None)
        if wizard is not None:
            self.draw_tag(surface, "P1", P1_COLOR, wizard.rect)
        rect = p2.rect
        pygame.draw.ellipse(surface, P2_COLOR, rect.inflate(18, 18), 3)
        self.draw_tag(surface, "P2", P2_COLOR, rect)
        centre = pygame.Vector2(rect.center)
        tip = centre + p2.facing * (max(rect.size) / 2 + 22)
        side = p2.facing.rotate(90) * 8
        base = tip - p2.facing * 14
        pygame.draw.polygon(surface, P2_COLOR, [tip, base + side, base - side])

    def draw_tag(self, surface, text, color, rect):
        label = self.tag_font.render(text, True, color)
        box = label.get_rect(midbottom=(rect.centerx, rect.top - 14)).inflate(8, 2)
        pygame.draw.rect(surface, (15, 15, 22), box, border_radius=4)
        surface.blit(label, label.get_rect(center=box.center))

    def draw_message(self, surface, text, note=""):
        """A banner at the top of the arena (the explanations of the tutorial)."""
        label = self.message_font.render(text, True, (245, 245, 245))
        small = self.note_font.render(note, True, (245, 200, 70))
        width = max(label.get_width(), small.get_width()) + 40
        box = pygame.Rect(0, 0, width, 66)
        box.midtop = (surface.get_width() // 2, 30)
        shade = pygame.Surface(box.size, pygame.SRCALPHA)
        shade.fill((10, 10, 20, 200))
        surface.blit(shade, box)
        pygame.draw.rect(surface, self.theme.border_color, box, 2, border_radius=6)
        surface.blit(small, small.get_rect(midtop=(box.centerx, box.top + 8)))
        surface.blit(label, label.get_rect(midtop=(box.centerx, box.top + 30)))

    def draw_paused(self, surface):
        shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        shade.fill((0, 0, 0, 120))
        surface.blit(shade, (0, 0))
        text = self.pause_font.render("PAUSED", True, (245, 200, 70))
        surface.blit(text, text.get_rect(center=surface.get_rect().center))

    def draw_object(self, surface, obj):
        image = self.images.get(obj)
        if getattr(obj, "is_copy", False):      # a copy of the wizard: see-through
            image = image.copy()
            image.set_alpha(150)
        surface.blit(image, obj.rect)

    def board_view(self):
        """The arena picture is rebuilt only when the model creates a new board."""
        if self._board_view is None or self._board_view.board is not self.model.board:
            self._board_view = BoardView(self.model.board, self.theme)
        return self._board_view

    def update_caption(self):
        """Window title (the score, health and status are now in the information panel)."""
        caption = self.theme.title
        if caption != self._caption:
            pygame.display.set_caption(caption)
            self._caption = caption
