"""
Responsibility (aelmeski):
- Verify parsing of valid JSON configs with and without '#' comments.
- Verify warn-and-default fallback on missing keys, bad types, and
  out-of-range values (no clamping).
- Verify filename allowlist, level padding/trimming, and zero crashes.
"""

import json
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
        # 1. Missing file -> defaults without crashing
        cfg = loader.load_config(f"{tmp}/does_not_exist.json")
        assert cfg.lives == 3
        assert len(cfg.levels) == 10

        # 2. Invalid UTF-8 bytes -> defaults without crashing
        bad_bytes = Path(tmp) / "binary.json"
        bad_bytes.write_bytes(b"\xff\xfe\x00\x01")
        cfg = loader.load_config(str(bad_bytes))
        assert cfg.lives == 3

        # 3. Broken JSON syntax -> defaults
        cfg = write_and_load(tmp, "broken.json", '{"lives": 5, ')
        assert cfg.lives == 3

        # 4. Top-level JSON is a list instead of an object { }
        cfg = write_and_load(tmp, "list.json", "[1, 2, 3]")
        assert cfg.seed == 42

        # 5. '#' comments + valid values (no '//')
        valid_with_comments = """
        # Main settings
        {
            # Player lives
            "lives": 5,
            "seed": 123,
            "highscore_filename": "my_scores-1.txt"
        }
        """
        cfg = write_and_load(tmp, "comments.json", valid_with_comments)
        assert cfg.lives == 5
        assert cfg.seed == 123
        assert cfg.highscore_filename == "my_scores-1.txt"

        # 6. Unsupported '//' comment -> invalid JSON -> defaults
        cpp_comment = '{\n // unsupported\n "lives": 5\n}'
        cfg = write_and_load(tmp, "cpp_comment.json", cpp_comment)
        assert cfg.lives == 3

        # 7. Wrong types (including bool trap) -> defaults
        wrong_types = '{"lives": true, "seed": "not_a_number"}'
        cfg = write_and_load(tmp, "types.json", wrong_types)
        assert cfg.lives == 3
        assert cfg.seed == 42

        # 8. Out-of-range numbers -> default fallback (no clamping)
        out_of_range = '{"lives": -10, "level_max_time": 99999}'
        cfg = write_and_load(tmp, "range.json", out_of_range)
        assert cfg.lives == 3
        assert cfg.level_max_time == 90

        # 9. Unsafe or invalid highscore_filename -> default
        bad_names: list[object] = [
            "../secret.txt",
            ".",
            "..",
            "bad name!.txt",
            "",
            123,
        ]
        for idx, bad in enumerate(bad_names):
            raw = json.dumps({"highscore_filename": bad})
            cfg = write_and_load(tmp, f"name_{idx}.json", raw)
            assert cfg.highscore_filename == "highscores.txt"

        # 10. Short levels + invalid entry + bad width -> padded to 10
        short_levels = """
        {
            "levels": [
                {"width": 20, "height": 20},
                "invalid_entry",
                {"width": 999, "height": 20}
            ]
        }
        """
        cfg = write_and_load(tmp, "levels_short.json", short_levels)
        assert len(cfg.levels) == 10
        assert (cfg.levels[0].width, cfg.levels[0].height) == (20, 20)
        assert (cfg.levels[1].width, cfg.levels[1].height) == (17, 13)
        assert (cfg.levels[2].width, cfg.levels[2].height) == (19, 20)

        # 11. Too many levels (> max_levels) -> trimmed to 10
        twelve_levels = json.dumps(
            {"levels": [{"width": 20, "height": 15}] * 12}
        )
        cfg = write_and_load(tmp, "levels_long.json", twelve_levels)
        assert len(cfg.levels) == 10

        # 12. Unknown keys -> ignored without crashing
        unknown = '{"lives": 4, "cheat_god_mode": true}'
        cfg = write_and_load(tmp, "unknown.json", unknown)
        assert cfg.lives == 4

    print("\nAll ConfigLoader edge-case tests passed!")


if __name__ == "__main__":
    main()
