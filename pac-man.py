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

import pygame

from pacman.config.loader import ConfigLoader
from pacman.core.game import Game
from pacman.highscore.manager import HighscoreManager
from pacman.maze.grid import DOWN, LEFT, RIGHT, UP
from pacman.ui.assets import clock, screen
from pacman.ui.menu import MainMenu
from pacman.ui.renderer import GameRenderer
from pacman.ui.screens import EndScreen, PauseMenu


class PacMan:
    """Connect MainMenu, Game backend, GameRenderer, Pause, and End screens."""

    def __init__(self, display: pygame.Surface, app_clock: pygame.time.Clock, highscore_manager: HighscoreManager) -> None:
        self.screen: pygame.Surface = display
        self.clock: pygame.time.Clock = app_clock
        self.highscore_manager: HighscoreManager = highscore_manager
        self.menu: MainMenu = MainMenu(self.screen, self.clock, self.highscore_manager)
        self.pause_menu: PauseMenu = PauseMenu(self.screen, self.clock)
        self.end_screen: EndScreen = EndScreen(self.screen, self.clock, self.highscore_manager)

    def run_game(self) -> str:
        """Run one game session and return the next app state."""
        try:
            config = ConfigLoader().load_config("config.json")
            game = Game(config)
        except (RuntimeError, ValueError) as err:
            print("Failed to start game:", err)
            return "Menu"

        renderer = GameRenderer(self.screen, self.clock)

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP or event.key == pygame.K_w:
                        game.handle_input(UP)
                    elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                        game.handle_input(DOWN)
                    elif event.key == pygame.K_LEFT or event.key == pygame.K_a:
                        game.handle_input(LEFT)
                    elif event.key == pygame.K_RIGHT or event.key == pygame.K_d:
                        game.handle_input(RIGHT)
                    elif event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                        # Capture the active maze before pausing
                        renderer.draw(game.get_state())
                        frozen_frame = self.screen.copy()
                        game.toggle_pause()

                        resumed = False
                        while True:
                            pause_choice = self.pause_menu.show_pause_menu(frozen_frame)

                            if pause_choice == "Instructions":
                                # Check exact method name in menu.py
                                instr_result = self.menu.show_instructions()
                                if instr_result == "Exit":
                                    return "Exit"
                                # Loops back to PauseMenu with same frozen_frame

                            elif pause_choice == "Resume":
                                game.toggle_pause()
                                self.clock.tick(60)
                                resumed = True
                                break

                            else:
                                # "Restart", "Menu", or "Exit"
                                return pause_choice

                        if resumed:
                            # Skip leftover keys queued on the frame we paused
                            break

            try:
                game.update()
            except (RuntimeError, ValueError) as err:
                print("Failed to load next level:", err)
                return "Menu"

            state = game.get_state()
            renderer.draw(state)
            pygame.display.update()

            if state["level_completed"] and not state["game_over"]:
                result = renderer.show_level_completed(state["level"])
                if result == "Exit":
                    return "Exit"

            if state["game_over"]:
                return self.end_screen.show_end_screen(state["score"], state["game_won"])

            self.clock.tick(60)

    def run(self) -> None:
        """Route between menu, active gameplay, and highscores until Exit."""
        state = "Menu"
        while state != "Exit":
            if state == "Menu" or state == "Main Menu":
                state = self.menu.run()
            elif (state == "Start Game" or state == "Play Again" or state == "Play" or state == "Restart"):
                state = self.run_game()
            elif state == "View Highscores":
                state = self.menu.show_view_highscores()
            else:
                state = "Exit"


def main() -> None:
    """Initialize Pygame, launch PacManApp, and shut down cleanly."""
    pygame.init()
    highscore_manager = HighscoreManager("pacman/highscores.txt")
    app = PacMan(screen, clock, highscore_manager)
    app.run()
    pygame.quit()


if __name__ == "__main__":
    main()