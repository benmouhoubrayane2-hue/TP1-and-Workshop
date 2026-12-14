"""Reflection tools: classes found by their name and objects created while the game runs.

The content files (content/worlds, content/levels) only contain TEXT, such as
"model.new_monsters.Dragon". Reflection turns that text into real objects:

- load_class()     imports the module (importlib) and takes the class from it (getattr),
                   then checks with issubclass() that it is the right kind of class;
- create()         reads the constructor's parameters (inspect.signature) and gives it only
                   the arguments it asks for: a Dragon gets the board, a Zombie does not;
- apply_settings() changes attributes named in the file (hasattr / setattr), or calls a
                   method of the object when the name is a method (callable).

Nothing here knows Zombie, Dragon or Robot: a class added later works without any change.
"""
import importlib
import inspect


class ContentError(Exception):
    """A content file names something that does not exist or does not fit."""


def load_class(path, base=None):
    """"model.new_monsters.Dragon" -> the class Dragon. `base`: the class it must extend."""
    module_name, _, class_name = path.rpartition(".")
    if not module_name:
        raise ContentError(f"'{path}': give the module and the class, e.g. model.new_monsters.Dragon")
    try:
        module = importlib.import_module(module_name)
    except ImportError:
        raise ContentError(f"'{path}': there is no module '{module_name}'") from None
    cls = getattr(module, class_name, None)
    if not isinstance(cls, type):
        raise ContentError(f"'{path}': the module '{module_name}' has no class '{class_name}'")
    if base is not None and not issubclass(cls, base):
        raise ContentError(f"'{path}': {cls.__name__} is not a {base.__name__}")
    return cls


def create(cls, available):
    """Create a `cls` object. `available` holds every argument the game can give
    (x, y, target, board...); the constructor only receives those it declares."""
    parameters = inspect.signature(cls).parameters
    missing = [name for name, p in parameters.items()
               if p.default is p.empty and p.kind is p.POSITIONAL_OR_KEYWORD and name not in available]
    if missing:
        raise ContentError(f"{cls.__name__} needs {', '.join(missing)}, which the game cannot give")
    return cls(**{name: available[name] for name in parameters if name in available})


def apply_settings(obj, settings):
    """{"speed": 60, "strengthen": 3}: an attribute is changed, a method is called."""
    for name, value in (settings or {}).items():
        if name.startswith("_") or not hasattr(obj, name):
            raise ContentError(f"{type(obj).__name__} has no attribute '{name}'")
        member = getattr(obj, name)
        if callable(member):
            member(*value) if isinstance(value, list) else member(value)
        else:
            try:
                setattr(obj, name, value)
            except AttributeError:
                raise ContentError(f"{type(obj).__name__}.{name} cannot be changed") from None
    return obj


def class_path(cls):
    """The text that names a class in a content file (the opposite of load_class)."""
    return f"{cls.__module__}.{cls.__qualname__}"
