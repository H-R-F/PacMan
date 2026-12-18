"""
Responsibility (aelmeski):
- Load highscores from a text file on disk at startup and save updates.
- Maintain and sort Top 10 scores in descending order.
- Validate player names (1 to 10 chars, alphanumeric and spaces only).
- Validate scores (non-negative integers, rejecting booleans).
- Never raise unhandled exceptions or show tracebacks to the user.
"""

from typing import Any


class HighScoreEntry:
    """Store one validated record(player name and score)"""

    def __init__(self, name: str, score: int) -> None:
        """Initialize a score entry"""
        self.name: str = name
        self.score: int = score

class HighscoreManager:
    """Load, validate, sort, and keep Top 10 highscores"""

    def __init__(self, filename: str) -> None:
        """Initialize the manager and load existing scores from disk"""
        self.filename: str = filename
        self.entries: list[HighScoreEntry] = []
        self.load()

    def warn(self, message: str) -> None:
        """Print a non-fatal highscore warning to the user"""
        print(f"[HIGHSCORE] Warning: {message}")

    def validate_name(self, value: Any) -> str | None:
        """Return a valid name or None"""
        if not isinstance(value, str):
            return None
        cleaned = value.strip()
        if not cleaned or len(cleaned) > 10:
            return None
        for char in cleaned:
            if not (char.isascii() and (char.isalnum() or char == " ")):
                return None
        return cleaned

    def validate_score(self, value: Any) -> int | None:
        """Return a non-negative int score or None"""
        if isinstance(value, bool) or not isinstance(value, int):
            return None
        if value < 0:
            return None
        return value

    def parse_line(self, line: str, line_num: int) -> HighScoreEntry | None:
        """Parse one 'name:score' line into a HighScoreEntry, or None"""
        if line.count(":") != 1:
            self.warn(f"Line {line_num} has invalid format; expected 'name:score'.")
            return None

        raw_name, raw_score = line.split(":")
        name = self.validate_name(raw_name)
        score_text = raw_score.strip()

        if name is None or not score_text:
            self.warn(f"Line {line_num} has invalid name or score; skipped.")
            return None

        if not (score_text.isascii() and score_text.isdigit()):
            self.warn(f"Line {line_num} has invalid score; skipped.")
            return None

        return HighScoreEntry(name, int(score_text))

    def name_exists(self, name: Any) -> bool:
        """Return True if an exact case-sensitive name is already stored"""
        valid_name = self.validate_name(name)
        if valid_name is None:
            return False
        for entry in self.entries:
            if entry.name == valid_name:
                return True
        return False

    def load(self) -> list[HighScoreEntry]:
        """Read and validate highscores line by line without crashing"""
        self.entries = []
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                lines = file.readlines()
        except FileNotFoundError:
            return []
        except UnicodeDecodeError:
            self.warn("Highscore file is not valid UTF-8.")
            return []
        except (OSError, ValueError) as error:
            self.warn(f"Could not read highscore file: {error}")
            return []

        for i in range(len(lines)):
            stripped = lines[i].strip()
            if stripped:
                entry = self.parse_line(stripped, i + 1)
                if entry is not None:
                    self.entries.append(entry)

        self.sort_entries()
        return self.get_top_scores()

    def save(self) -> bool:
        """Write the current Top 10 entries to disk as 'name:score'"""
        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                for entry in self.entries:
                    file.write(f"{entry.name}:{entry.score}\n")
        except (OSError, ValueError) as error:
            self.warn(f"Could not save highscore file: {error}")
            return False
        return True

    def sort_entries(self) -> None:
        """Sort all entries descending and drop exact duplicate names."""
        self.entries.sort(key=lambda entry: entry.score, reverse=True)

        unique_entries: list[HighScoreEntry] = []
        seen_names: set[str] = set()

        for entry in self.entries:
            if entry.name not in seen_names:
                seen_names.add(entry.name)
                unique_entries.append(entry)

        self.entries = unique_entries

    def get_top_scores(self) -> list[HighScoreEntry]:
        """Return a copy of the Top 10 scores for display."""
        return list(self.entries[:10])

    def is_high_score(self, score: Any) -> bool:
        """Return True if a valid score qualifies for the Top 10."""
        valid_score = self.validate_score(score)
        if valid_score is None:
            return False
        if len(self.entries) < 10:
            return True
        return valid_score > self.entries[9].score

    def add_score(self, name: Any, score: Any) -> bool:
        """Validate, insert, sort, and persist every valid score."""
        valid_name = self.validate_name(name)
        if valid_name is None:
            self.warn(f"Invalid player name: {name!r}")
            return False
        if self.name_exists(valid_name):
            self.warn(f"Player name already exists: {valid_name!r}")
            return False

        valid_score = self.validate_score(score)
        if valid_score is None:
            self.warn(f"Invalid score value: {score!r}")
            return False

        self.entries.append(HighScoreEntry(valid_name, valid_score))
        self.sort_entries()
        if not self.save():
            return False

        return True


