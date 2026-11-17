"""
Responsibility (aelmeski): 
- Read JSON configuration files supporting line comments ('#' and '//').
- Validate required game parameters and level dimensions.
- Clamp invalid values to safe defaults with clear warning messages.
- Never raise unhandled exceptions or show tracebacks to the user.
"""

import json
from typing import Any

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
    "lives": (1, 9),
    "pacgum": (0, 10000),
    "level_max_time": (10, 999),
    "points_per_pacgum": (1, 100),
    "points_per_super_pacgum": (1, 1000),
    "points_per_ghost": (1, 1000),
    "seed": (0, 4294967295),
    "width": (5, 45),
    "height": (5, 35),
    "levels": (10, 50),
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
    """Store validated width and height for one level."""

    def __init__(self, width: int, height: int) -> None:
        """Initialize a level's dimensions."""
        self.width: int = width
        self.height: int = height


class GameConfig:
    """Store all validated game configuration settings."""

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
        """Initialize all game settings."""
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
    """Parse and validate JSON configuration files with safe defaults."""

    def warn(self, message: str) -> None:
        """Print a non-fatal configuration warning to the user."""
        print(f"[CONFIG] Warning: {message}")

    def default_levels(self) -> list[LevelConfig]:
        """Build the default list of LevelConfig objects."""
        levels: list[LevelConfig] = []
        for width, height in DEFAULT_LEVELS:
            levels.append(LevelConfig(width, height))
        return levels

    def default_config(self) -> GameConfig:
        """Return a GameConfig filled with safe default values."""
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

    def read_text(self, path: str) -> str | None:
        """Read the config file as UTF-8 text; return None on failure."""
        try:
            with open(path, "r", encoding="utf-8") as file:
                return file.read()
        except FileNotFoundError:
            self.warn("Config file not found.")
        except OSError as error:
            self.warn(f"Could not read config file: {error}")
        except UnicodeDecodeError:
            self.warn("Config file is not valid UTF-8.")
        return None

    def blank_comments(self, text: str) -> str:
        """Replace full-line '#' and '//' comments with spaces."""
        lines: list[str] = []
        for line in text.splitlines(keepends=True):
            content = line.rstrip("\r\n")
            newline = line[len(content):]
            stripped = content.lstrip()
            if stripped.startswith("#") or stripped.startswith("//"):
                lines.append(" " * len(content) + newline)
            else:
                lines.append(line)
        return "".join(lines)

    def parse(self, text: str) -> dict[str, Any] | None:
        """Parse JSON text and return it as a dict, or None if invalid."""
        try:
            result = json.loads(text)
        except json.JSONDecodeError as error:
            self.warn(
                f"Invalid JSON at line {error.lineno}, "
                f"column {error.colno}: {error.msg}"
            )
            return None
        if not isinstance(result, dict):
            self.warn("Top level must be an object { }.")
            return None
        return result

    def read_setting(
        self,
        raw: dict[str, Any],
        key: str,
        low: int,
        high: int,
        default: int,
    ) -> int:
        """Return raw[key] validated as an int clamped to [low, high]."""
        if key not in raw:
            self.warn(f"'{key}' is missing; using default {default}")
            return default
        value = raw[key]
        if isinstance(value, bool) or not isinstance(value, int):
            self.warn(
                f"{key} = {value!r} is not a valid int; "
                f"using default {default}"
            )
            return default
        if value < low:
            self.warn(
                f"{key} = {value} is below the minimum {low}; using {low}"
            )
            return low
        if value > high:
            self.warn(
                f"{key} = {value} is above the maximum {high}; using {high}"
            )
            return high
        return value

    def read_filename(
        self, raw: dict[str, Any], key: str, default: str
    ) -> str:
        """Return a safe plain file name without folders or control chars."""
        if key not in raw:
            self.warn(f"'{key}' is missing; using default {default!r}")
            return default
        value = raw[key]
        if not isinstance(value, str) or not value.strip():
            self.warn(
                f"{key} = {value!r} is not a valid file name; "
                f"using default {default!r}"
            )
            return default
        cleaned = value.strip()
        if cleaned in (".", "..") or len(cleaned) > 100:
            self.warn(
                f"{key} = {value!r} is not a valid file name; "
                f"using default {default!r}"
            )
            return default
        for char in cleaned:
            if char == "/" or char == "\\" or ord(char) < 32:
                self.warn(
                    f"{key} = {value!r} must be a plain file name "
                    f"(no folders); using default {default!r}"
                )
                return default
        return cleaned

    def read_levels(self, raw_list: Any) -> list[LevelConfig]:
        """Validate 'levels' and return a list of LevelConfig objects."""
        defaults = self.default_levels()
        min_levels, max_levels = LIMITS["levels"]
        w_low, w_high = LIMITS["width"]
        h_low, h_high = LIMITS["height"]

        if not isinstance(raw_list, list) or not raw_list:
            self.warn(
                "'levels' is missing or is not a non-empty list; "
                "using the default levels"
            )
            return defaults

        if len(raw_list) > max_levels:
            self.warn(
                f"{len(raw_list)} levels given; "
                f"using only the first {max_levels}"
            )
            raw_list = raw_list[:max_levels]

        levels: list[LevelConfig] = []
        for index, entry in enumerate(raw_list):
            fallback = defaults[min(index, len(defaults) - 1)]
            if not isinstance(entry, dict):
                self.warn(
                    f"level {index + 1} is not an object; "
                    "using its default size"
                )
                levels.append(fallback)
                continue
            width = self.read_setting(
                entry, "width", w_low, w_high, fallback.width
            )
            height = self.read_setting(
                entry, "height", h_low, h_high, fallback.height
            )
            levels.append(LevelConfig(width, height))

        if len(levels) < min_levels:
            self.warn(
                f"only {len(levels)} levels given, at least {min_levels} "
                "are needed; adding default levels"
            )
            while len(levels) < min_levels:
                idx = min(len(levels), len(defaults) - 1)
                levels.append(defaults[idx])
        return levels

    def load_config(self, path: str) -> GameConfig:
        """Load the config file and always return a valid GameConfig."""
        text = self.read_text(path)
        if text is None:
            return self.default_config()

        raw = self.parse(self.blank_comments(text))
        if raw is None:
            return self.default_config()

        for key in raw:
            if key not in KNOWN_KEYS:
                self.warn(f"Unknown key {key!r} ignored")

        values: dict[str, int] = {}
        for key in DEFAULT_INTS:
            low, high = LIMITS[key]
            values[key] = self.read_setting(
                raw, key, low, high, DEFAULT_INTS[key]
            )

        filename = self.read_filename(
            raw, "highscore_filename", DEFAULT_FILENAME
        )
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
