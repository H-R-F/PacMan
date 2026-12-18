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

from pacman.highscore.manager import HighscoreManager
from pacman.ui.assets import (
    HEIGHT,
    LIGHT_GRAY,
    WIDTH,
    clock,
    font,
    font_trailer,
    screen,
    sub_background,
)
from pacman.ui.screens import show_end_screen


def main():
    highscore_manager = HighscoreManager("pacman/highscores.txt")
    info_font = pygame.font.Font(
        "pacman/assets/TextFont/Orbitron/static/Orbitron-Regular.ttf", 20
    )

    CYAN = (0, 230, 255)
    test_score = 1250
    last_result = "None yet"
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_1 or event.key == pygame.K_g:
                    # Test Game Over (is_victory = False)
                    last_result = show_end_screen(
                        screen, clock, highscore_manager, test_score, False
                    )
                    print("Game Over returned:", last_result)
                    if last_result == "Exit":
                        running = False

                elif event.key == pygame.K_2 or event.key == pygame.K_v:
                    # Test Victory (is_victory = True)
                    last_result = show_end_screen(
                        screen, clock, highscore_manager, test_score, True
                    )
                    print("Victory returned:", last_result)
                    if last_result == "Exit":
                        running = False

                elif event.key == pygame.K_UP:
                    test_score = test_score + 100

                elif event.key == pygame.K_DOWN:
                    test_score = test_score - 100
                    if test_score < 0:
                        test_score = 0

        screen.blit(sub_background, (0, 0))

        title_surf = font.render("END SCREEN TESTER", True, "YELLOW")
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 110))
        screen.blit(title_surf, title_rect)

        score_surf = info_font.render(
            "Test score: " + str(test_score), True, CYAN
        )
        score_rect = score_surf.get_rect(center=(WIDTH // 2, 220))
        screen.blit(score_surf, score_rect)

        lines = [
            "1 or G : Test Game Over Screen",
            "2 or V : Test Victory Screen",
            "UP / DOWN : Change Test Score (+100 / -100)",
            "ESC : Quit",
        ]

        start_y = 320
        for i in range(len(lines)):
            line_surf = info_font.render(lines[i], True, "WHITE")
            line_rect = line_surf.get_rect(center=(WIDTH // 2, start_y + (i * 50)))
            screen.blit(line_surf, line_rect)

        status_text = (
            "Last returned: " + last_result
            + "   |   Saved scores: " + str(len(highscore_manager.entries))
        )
        status_surf = font_trailer.render(status_text, True, LIGHT_GRAY)
        status_rect = status_surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 24))
        screen.blit(status_surf, status_rect)

        pygame.display.update()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()
