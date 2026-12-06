"""
Responsibility (aelmeski):
- Load highscores from a text file on disk at startup and save updates.
- Maintain and sort Top 10 scores in descending order.
- Validate player names (max 10 chars, alphanumeric and spaces only).
- Validate scores (strictly non-negative integers).
- Stay robust against missing, corrupted, or permission-locked files.
"""

from typing import Any

MAX_ENTRIES: int = 10
MAX_NAME_LEN: int = 10
DELIMITER: str = ":"
ALLOWED_NAME_CHARS: str = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789 "
)
DIGITS: str = "0123456789"


class ScoreEntry:
    """Store one validated leaderboard record (player name and score)."""

    def __init__(self, name: str, score: int) -> None:
        """Initialize a score entry."""
        self.name: str = name
        self.score: int = score


class HighscoreManager:
    """Load, validate, sort, and persist Top 10 highscores in a text file."""

    def __init__(self, filename: str) -> None:
        """Initialize the manager and load existing scores from disk."""
        self.filename: str = filename
        self.entries: list[ScoreEntry] = []
        self.load()

    def warn(self, message: str) -> None:
        """Print a non-fatal highscore warning to the console."""
        print(f"[HIGHSCORE] Warning: {message}")

    def validate_name(self, value: Any) -> str | None:
        """Return a trimmed valid name (1..10 alnum/space chars) or None."""
        if not isinstance(value, str):
            return None
        cleaned = value.strip()
        if not cleaned or len(cleaned) > MAX_NAME_LEN:
            return None
        for char in cleaned:
            if char not in ALLOWED_NAME_CHARS:
                return None
        return cleaned

    def validate_score(self, value: Any) -> int | None:
        """Return a non-negative int score (excluding bools) or None."""
        if isinstance(value, bool) or not isinstance(value, int):
            return None
        if value < 0:
            return None
        return value

    def parse_line(self, line: str, line_num: int) -> ScoreEntry | None:
        """Parse one 'name:score' line into a ScoreEntry, or return None."""
        if line.count(DELIMITER) != 1:
            self.warn(
                f"Line {line_num} has invalid format; expected 'name:score'."
            )
            return None

        raw_name, raw_score = line.split(DELIMITER)
        name = self.validate_name(raw_name)
        score_text = raw_score.strip()

        if name is None or not score_text:
            self.warn(f"Line {line_num} has invalid name or score; skipped.")
            return None

        for char in score_text:
            if char not in DIGITS:
                self.warn(f"Line {line_num} has invalid score; skipped.")
                return None

        return ScoreEntry(name, int(score_text))

    def get_entry_score(self, entry: ScoreEntry) -> int:
        """Return the score value used as the sort key."""
        return entry.score

    def sort_and_trim(self) -> None:
        """Sort entries from highest to lowest and keep at most Top 10."""
        self.entries.sort(key=self.get_entry_score, reverse=True)
        self.entries = self.entries[:MAX_ENTRIES]

    def load(self) -> list[ScoreEntry]:
        """Read and validate highscores line by line without crashing."""
        self.entries = []
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                lines = file.readlines()
        except FileNotFoundError:
            return []
        except OSError as error:
            self.warn(f"Could not read highscore file: {error}")
            return []
        except UnicodeDecodeError:
            self.warn("Highscore file is not valid UTF-8.")
            return []

        line_num = 1
        for raw_line in lines:
            stripped = raw_line.strip()
            if stripped:
                entry = self.parse_line(stripped, line_num)
                if entry is not None:
                    self.entries.append(entry)
            line_num += 1

        self.sort_and_trim()
        return self.get_top_scores()

    def save(self) -> bool:
        """Write the current Top 10 entries to disk as 'name:score' lines."""
        try:
            with open(self.filename, "w", encoding="utf-8") as file:
                for entry in self.entries:
                    file.write(f"{entry.name}{DELIMITER}{entry.score}\n")
        except OSError as error:
            self.warn(f"Could not save highscore file: {error}")
            return False
        return True

    def get_top_scores(self) -> list[ScoreEntry]:
        """Return a copy of the Top 10 scores so callers cannot mutate it."""
        return list(self.entries)

    def is_high_score(self, score: Any) -> bool:
        """Return True if a valid score qualifies for the Top 10."""
        valid_score = self.validate_score(score)
        if valid_score is None:
            return False
        if len(self.entries) < MAX_ENTRIES:
            return True
        return valid_score > self.entries[-1].score

    def add_score(self, name: Any, score: Any) -> bool:
        """Validate, insert, sort, trim, and persist a qualifying score."""
        valid_name = self.validate_name(name)
        if valid_name is None:
            self.warn(f"Invalid player name: {name}")
            return False
        valid_score = self.validate_score(score)
        if valid_score is None:
            self.warn(f"Invalid score value: {score}")
            return False
        if not self.is_high_score(valid_score):
            return False

        self.entries.append(ScoreEntry(valid_name, valid_score))
        self.sort_and_trim()
        self.save()
        return True
