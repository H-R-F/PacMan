"""
Responsibility(aelmeski):
- Read JSON configuration files supporting line comments ('#' and '//')
- Validate required game parameters and level dimensions
- Clamp invalid values to safe defaults with clear warning messages
- Never raise unhandled exceptions or show tracebacks to the user
"""

import json
from typing import Any

ALLOWED_FILE_CHARS: str = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789._-"
)

DEFAULT_INTS: dict[str, int] = {
    "lives": 3,
    "pacgum": 0,
    "points_per_pacgum": 10,
    "points_per_super_pacgum": 50,
    "points_per_ghost": 200,
    "seed": 42,
    "level_max_time": 90,
}

DEFAULT_FILENAME: str = "highscores.txt"

DEFAULT_LEVELS: list[tuple[int, int]] = [
    (15, 11),
    (17, 13),
    (19, 15),
    (21, 15),
    (23, 17),
    (25, 19),
    (27, 21),
    (29, 21),
    (31, 23),
    (33, 25),
]

LIMITS: dict[str, tuple[int, int]] = {
    "lives": (1, 5),
    "pacgum": (0, 42),
    "level_max_time": (60, 300),
    "points_per_pacgum": (1, 100),
    "points_per_super_pacgum": (1, 500),
    "points_per_ghost": (1, 1000),
    "seed": (1, 2147483647),
    "width": (15, 33),
    "height": (11, 25),
    "levels": (10, 10)
}

KNOWN_KEYS: tuple[str, ...] = (
    "lives",
    "pacgum",
    "points_per_pacgum",
    "points_per_super_pacgum",
    "points_per_ghost",
    "seed",
    "level_max_time",
    "highscore_filename",
    "levels",
)


class LevelConfig:
    """Store validated width and height for one level"""

    def __init__(self, width: int, height: int) -> None:
        """Initialize a level's dimensions."""
        self.width: int = width
        self.height: int = height


class GameConfig:
    """Store all validated game configuration settings"""

    def __init__(
        self,
        lives: int,
        pacgum: int,
        points_per_pacgum: int,
        points_per_super_pacgum: int,
        points_per_ghost: int,
        seed: int,
        level_max_time: int,
        highscore_filename: str,
        levels: list[LevelConfig],
    ) -> None:
        """Initialize all game settings"""
        self.lives: int = lives
        self.pacgum: int = pacgum
        self.points_per_pacgum: int = points_per_pacgum
        self.points_per_super_pacgum: int = points_per_super_pacgum
        self.points_per_ghost: int = points_per_ghost
        self.seed: int = seed
        self.level_max_time: int = level_max_time
        self.highscore_filename: str = highscore_filename
        self.levels: list[LevelConfig] = levels


class ConfigLoader:
    """Parse and validate JSON configuration files with safe defaults"""

    def warn(self, message: str) -> None:
        """Print a non-fatal configuration warning to the user"""
        print(f"[CONFIG] Warning: {message}")

    def default_levels(self) -> list[LevelConfig]:
        """Build the default list of LevelConfig objects"""
        levels: list[LevelConfig] = []
        for width, height in DEFAULT_LEVELS:
            levels.append(LevelConfig(width, height))
        return levels

    def default_config(self) -> GameConfig:
        """Return a GameConfig filled with safe default values"""
        return GameConfig(
            lives=DEFAULT_INTS["lives"],
            pacgum=DEFAULT_INTS["pacgum"],
            points_per_pacgum=DEFAULT_INTS["points_per_pacgum"],
            points_per_super_pacgum=DEFAULT_INTS["points_per_super_pacgum"],
            points_per_ghost=DEFAULT_INTS["points_per_ghost"],
            seed=DEFAULT_INTS["seed"],
            level_max_time=DEFAULT_INTS["level_max_time"],
            highscore_filename=DEFAULT_FILENAME,
            levels=self.default_levels(),
        )

    def read_file(self, path: str) -> str | None:
        """Read the config file as UTF-8 text; return None on failure"""
        try:
            with open(path, "r", encoding="utf-8") as file:
                return file.read()
        except FileNotFoundError:
            self.warn("Config file not found.")
        except UnicodeDecodeError:
            self.warn("Config file is not valid UTF-8.")
        except (OSError, ValueError) as error:
            self.warn(f"Could not read config file: {error}")
        return None

    def skip_comments(self, text: str) -> str:
        """Replace full-line '#' comments with empty lines"""
        lines = text.splitlines()
        for i in range(len(lines)):
            if lines[i].lstrip().startswith("#"):
                lines[i] = ""
        return "\n".join(lines)

    def parse(self, text: str) -> dict[str, Any] | None:
        """Parse JSON text and return it as a dict, or None if invalid"""
        try:
            result = json.loads(text)
        except json.JSONDecodeError as error:
            self.warn(f"Invalid JSON at line {error.lineno}, column {error.colno}: {error.msg}")
            return None
        if not isinstance(result, dict):
            self.warn("Top level must be an object { }.")
            return None
        return result

    def read_setting(self, raw: dict[str, Any], key: str, low: int, high: int, default: int) -> int:
        """Return raw[key] if it is an int in [low, high], else default"""
        value = raw.get(key)
        if not isinstance(value, int) or isinstance(value, bool):
            self.warn(f"'{key}' is missing or not an int; using default {default}")
            return default
        if value < low or value > high:
            self.warn(f"'{key}' = {value} is out of range [{low}, {high}]; using default {default}")
            return default
        return value

    def read_filename(self, raw: dict[str, Any], key: str, default: str) -> str:
        """Return a valid filename using a strict character allowlist"""
        value = raw.get(key)
        if not isinstance(value, str):
            self.warn(f"'{key}' is missing or invalid; using default {default!r}")
            return default

        cleaned = value.strip()
        if not cleaned or cleaned in (".", ".."):
            self.warn(f"Invalid filename for '{key}'; using default {default!r}")
            return default

        if len(cleaned) > 100:
            self.warn("to long for a name of a file")
            return default

        for char in cleaned:
            if char not in ALLOWED_FILE_CHARS:
                self.warn(f"Invalid filename for '{key}'; using default {default!r}")
                return default
        return cleaned

    def read_levels(self, raw_list: Any) -> list[LevelConfig]:
        """Validate levels and return a list of LevelConfig"""
        defaults = self.default_levels()
        w_low, w_high = LIMITS["width"]
        h_low, h_high = LIMITS["height"]
        min_levels, max_levels = LIMITS["levels"]

        if not isinstance(raw_list, list) or len(raw_list) == 0:
            self.warn("'levels' is missing or invalid; using defaults")
            return defaults

        if len(raw_list) > max_levels:
            self.warn(f"Too many levels; keeping only the first {max_levels}")
            raw_list = raw_list[:max_levels]

        levels: list[LevelConfig] = []
        for i in range(len(raw_list)):
            if i < len(defaults):
                fallback = defaults[i]
            else:
                fallback = defaults[len(defaults) - 1]

            entry = raw_list[i]
            if not isinstance(entry, dict):
                self.warn(f"Level {i + 1} is invalid; using default")
                levels.append(fallback)
            else:
                width = self.read_setting(entry, "width", w_low, w_high, fallback.width)
                height = self.read_setting(entry, "height", h_low, h_high, fallback.height)
                levels.append(LevelConfig(width, height))

        if len(levels) < min_levels:
            self.warn(f"At least {min_levels} levels required; adding defaults")
            for i in range(len(levels), min_levels):
                if i < len(defaults):
                    levels.append(defaults[i])
                else:
                    levels.append(defaults[len(defaults) - 1])
        return levels

    def load_config(self, path: str) -> GameConfig:
        """Load the config file and always return a valid GameConfig"""
        text = self.read_file(path)
        if text is None:
            return self.default_config()

        raw = self.parse(self.skip_comments(text))
        if raw is None:
            return self.default_config()

        for key in raw:
            if key not in KNOWN_KEYS:
                self.warn(f"Unknown key {key!r} ignored")

        values: dict[str, int] = {}
        for key in DEFAULT_INTS:
            low, high = LIMITS[key]
            values[key] = self.read_setting(raw, key, low, high, DEFAULT_INTS[key])

        filename = self.read_filename(raw, "highscore_filename", DEFAULT_FILENAME)
        levels = self.read_levels(raw.get("levels"))

        return GameConfig(
            lives=values["lives"],
            pacgum=values["pacgum"],
            points_per_pacgum=values["points_per_pacgum"],
            points_per_super_pacgum=values["points_per_super_pacgum"],
            points_per_ghost=values["points_per_ghost"],
            seed=values["seed"],
            level_max_time=values["level_max_time"],
            highscore_filename=filename,
            levels=levels,
        )
