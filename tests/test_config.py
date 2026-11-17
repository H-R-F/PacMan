"""
Responsibility (aelmeski):
- Verify parsing of valid JSON configs with and without comments ('#', '//').
- Verify fallback and clamping behavior on missing keys, negative numbers, and bad types.
- Ensure no unexpected exceptions or crashes occur.
"""

from pathlib import Path
import tempfile
from pacman.config.loader import ConfigLoader, GameConfig


def write_and_load(
    folder: str, filename: str, content: str
) -> GameConfig:
    """Write content to a temporary file and load it with ConfigLoader."""
    file_path = Path(folder) / filename
    file_path.write_text(content, encoding="utf-8")
    loader = ConfigLoader()
    return loader.load_config(str(file_path))


def main() -> None:
    """Run edge-case checks on ConfigLoader."""
    loader = ConfigLoader()

    with tempfile.TemporaryDirectory() as tmp:
        # 1. Missing file -> must return defaults without crashing
        cfg = loader.load_config(f"{tmp}/does_not_exist.json")
        assert cfg.lives == 3
        assert len(cfg.levels) == 10

        # 2. Broken JSON syntax -> must fall back to defaults
        cfg = write_and_load(tmp, "broken.json", '{"lives": 5, ')
        assert cfg.lives == 3

        # 3. Top-level JSON is a list instead of an object { }
        cfg = write_and_load(tmp, "list.json", "[1, 2, 3]")
        assert cfg.seed == 42

        # 4. Comments (# and //) + valid values
        valid_with_comments = """
        # Main settings
        {
            // Player lives
            "lives": 5,
            "seed": 123
        }
        """
        cfg = write_and_load(tmp, "comments.json", valid_with_comments)
        assert cfg.lives == 5
        assert cfg.seed == 123

        # 5. Wrong types (including bool trap) -> fall back to defaults
        wrong_types = '{"lives": true, "seed": "not_a_number"}'
        cfg = write_and_load(tmp, "types.json", wrong_types)
        assert cfg.lives == 3
        assert cfg.seed == 42

        # 6. Out-of-bounds numbers -> clamped to min/max limits
        clamped = '{"lives": -10, "level_max_time": 99999}'
        cfg = write_and_load(tmp, "clamp.json", clamped)
        assert cfg.lives == 1
        assert cfg.level_max_time == 999

        # 7. Unsafe highscore_filename (path traversal) -> default filename
        bad_path = '{"highscore_filename": "../secret.txt"}'
        cfg = write_and_load(tmp, "path.json", bad_path)
        assert cfg.highscore_filename == "highscores.txt"

        # 8. Fewer than 10 levels + one invalid level entry -> padded to 10
        short_levels = """
        {
            "levels": [
                {"width": 20, "height": 20},
                "invalid_entry"
            ]
        }
        """
        cfg = write_and_load(tmp, "levels.json", short_levels)
        assert len(cfg.levels) == 10
        assert cfg.levels[0].width == 20
        assert (cfg.levels[1].width, cfg.levels[1].height) == (17, 13)

        # 9. Unknown keys -> ignored without error
        unknown = '{"lives": 4, "cheat_god_mode": true}'
        cfg = write_and_load(tmp, "unknown.json", unknown)
        assert cfg.lives == 4

    print("\nAll ConfigLoader edge-case tests passed!")


if __name__ == "__main__":
    main()
