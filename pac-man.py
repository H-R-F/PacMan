"""
Entry point for the Pac-Man application.

Responsibility:
- Parse CLI arguments (ensure exactly 1 argument is provided: config.json).
- Initialize Configuration, Game Engine, Highscore Manager, and GUI Renderer.
- Start the main game loop and handle clean exit without unhandled exceptions or tracebacks.
- Gracefully handle any catastrophic errors.

Assigned Developer:
- Pair Programming: P1 & P2
"""


import sys

from pacman.config.loader import ConfigLoader
from pacman.core.game import Game


def main() -> int:
    """Check the argument, load the config and start the game."""
    if len(sys.argv) != 2 or not sys.argv[1].lower().endswith(".json"):
        print("Usage: python3 pac-man.py <config.json>")
        return 1

    try:
        config = ConfigLoader().load_config(sys.argv[1])
        game = Game(config)
        # P2: start the UI loop here, for example: run_ui(game)
        print(f"Game ready: level {game.current_level + 1}")
    except KeyboardInterrupt:
        return 0
    except Exception as error:
        print(f"[ERROR] {error}")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())