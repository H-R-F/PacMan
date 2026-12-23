"""
Main Menu & In-Game Pause Menu.
Responsibility (aelmeski):
- Render Main Menu interface:
  * Start Game (launch campaign)
  * View Highscores (display Top 10 scores with player names)
  * Instructions (display keyboard controls and game rules)
  * Exit (cleanly close application)
- Render Pause Menu interface:
  * Resume the ongoing game
  * Return to Main Menu
"""

import pygame
from pacman.highscore.manager import HighscoreManager
from pacman.ui.assets import *


class MainMenu:
    """Manage and render the Main Menu, Highscores, and Instructions views."""

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock, highscore_manager: HighscoreManager) -> None:
        """Initialize MainMenu with display surface, clock, and highscores."""
        self.screen: pygame.Surface = screen
        self.clock: pygame.time.Clock = clock
        self.highscore_manager: HighscoreManager = highscore_manager

    def draw_triangle(self, color: tuple[int, int, int] | str, rect: pygame.Rect) -> None:
        """Draw the selection triangle cursor to the left of a menu option."""
        tip = (rect.left - 12, rect.centery)
        top_corner = (rect.left - 26, rect.centery - 9)
        bottom_corner = (rect.left - 26, rect.centery + 9)
        pygame.draw.polygon(self.screen, color, [tip, top_corner, bottom_corner])

    def show_main_menu(self) -> str:
        """Render the main menu options and return the selected action."""
        selected_option = "Start Game"

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_DOWN:
                        if selected_option == "Start Game":
                            selected_option = "View Highscores"
                        elif selected_option == "View Highscores":
                            selected_option = "Instructions"
                        elif selected_option == "Instructions":
                            selected_option = "Exit"
                        elif selected_option == "Exit":
                            selected_option = "Start Game"
                    elif event.key == pygame.K_UP:
                        if selected_option == "Start Game":
                            selected_option = "Exit"
                        elif selected_option == "View Highscores":
                            selected_option = "Start Game"
                        elif selected_option == "Instructions":
                            selected_option = "View Highscores"
                        elif selected_option == "Exit":
                            selected_option = "Instructions"
                    elif event.key == pygame.K_RETURN:
                        return selected_option
                    elif event.key == pygame.K_ESCAPE:
                        return "Exit"

            self.screen.blit(background, (0, 0))
            self.screen.blit(play_text, play_rect)
            self.screen.blit(score_text, score_rect)
            self.screen.blit(instructions_text, instructions_rect)
            self.screen.blit(quit_text, quit_rect)
            self.screen.blit(manual_menu_text, manual_menu_rect)

            if selected_option == "Start Game":
                self.draw_triangle("YELLOW", play_rect)
            elif selected_option == "View Highscores":
                self.draw_triangle("YELLOW", score_rect)
            elif selected_option == "Instructions":
                self.draw_triangle("YELLOW", instructions_rect)
            elif selected_option == "Exit":
                self.draw_triangle("YELLOW", quit_rect)

            pygame.display.update()
            self.clock.tick(60)

    def show_view_highscores(self) -> str:
        """Render the Top 10 highscores screen and return next state."""
        # 1. Fetch current Top 10 entries
        entries = self.highscore_manager.get_top_scores()

        # 2. Static title, footer, and centered backdrop panel
        title_surf = font.render("HIGHSCORES", True, "YELLOW")
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 75))

        footer_surf = font_trailer.render("ESC: Back to Menu", True, LIGHT_GRAY)
        footer_rect = footer_surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        panel_width = 760
        panel_height = 560
        panel_rect = pygame.Rect((WIDTH - panel_width) // 2, 140, panel_width, panel_height)

        panel_bg = pygame.Surface(panel_rect.size)
        panel_bg.fill("BLACK")
        panel_bg.set_alpha(175)

        # 3. Pre-render either the empty message or the leaderboard table
        draw_items: list[tuple[pygame.Surface, pygame.Rect]] = []
        show_divider = False
        divider_y = 0

        if len(entries) == 0:
            empty_surf = header_font.render("NO SCORES YET", True, LIGHT_GRAY)
            empty_rect = empty_surf.get_rect(center=panel_rect.center)
            draw_items.append((empty_surf, empty_rect))
        else:
            show_divider = True
            rank_x = panel_rect.left + 60
            name_x = panel_rect.left + 220
            score_x = panel_rect.right - 60

            header_y = panel_rect.top + 28
            divider_y = header_y + 40

            # Column headers
            rank_hdr = header_font.render("RANK", True, CYAN)
            name_hdr = header_font.render("NAME", True, CYAN)
            score_hdr = header_font.render("SCORE", True, CYAN)

            draw_items.append((rank_hdr, rank_hdr.get_rect(topleft=(rank_x, header_y))))
            draw_items.append((name_hdr, name_hdr.get_rect(topleft=(name_x, header_y))))
            draw_items.append((score_hdr, score_hdr.get_rect(topright=(score_x, header_y))))

            # Score rows (up to 10 entries)
            start_y = divider_y + 22
            row_step = 44

            for index in range(len(entries)):
                entry = entries[index]
                rank_number = index + 1
                row_y = start_y + (index * row_step)

                if rank_number == 1:
                    row_color: tuple[int, int, int] | str = GOLD
                elif rank_number == 2:
                    row_color = SILVER
                elif rank_number == 3:
                    row_color = BRONZE
                else:
                    row_color = "WHITE"

                rank_surf = row_font.render(f"#{rank_number}", True, row_color)
                name_surf = row_font.render(entry.name, True, row_color)
                score_surf = row_font.render(str(entry.score), True, row_color)

                draw_items.append((rank_surf, rank_surf.get_rect(topleft=(rank_x, row_y))))
                draw_items.append((name_surf, name_surf.get_rect(topleft=(name_x, row_y))))
                draw_items.append((score_surf, score_surf.get_rect(topright=(score_x, row_y))))

        # 4. Display and input loop
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    return "Menu"

            self.screen.blit(sub_background, (0, 0))
            self.screen.blit(title_surf, title_rect)
            self.screen.blit(panel_bg, panel_rect.topleft)
            pygame.draw.rect(self.screen, CYAN, panel_rect, width=2)

            if show_divider:
                pygame.draw.line(self.screen, CYAN, (panel_rect.left + 40, divider_y), (panel_rect.right - 40, divider_y), 1)

            for surface, rect in draw_items:
                self.screen.blit(surface, rect)

            self.screen.blit(footer_surf, footer_rect)
            pygame.display.update()
            self.clock.tick(60)

    def show_instructions(self) -> str:
        """Render the single-page instructions screen and return next state."""
        title_surf = font.render("HOW TO PLAY", True, "YELLOW")
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 75))

        footer_surf = font_trailer.render(
            "ESC: Back to Menu", True, LIGHT_GRAY
        )
        footer_rect = footer_surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        panel_width = 760
        panel_height = 560
        panel_rect = pygame.Rect(
            (WIDTH - panel_width) // 2, 140, panel_width, panel_height
        )

        panel_bg = pygame.Surface(panel_rect.size)
        panel_bg.fill("BLACK")
        panel_bg.set_alpha(175)

        lines = [
            ("heading", "CONTROLS"),
            ("body", "- Arrow Keys / WASD: Move Pac-Man"),
            ("body", "- P / ESC: Pause or resume the game"),
            ("body", "- ENTER: Confirm selections"),
            ("gap", ""),
            ("heading", "GAME RULES"),
            ("body", "- Eat all Pac-Dots to clear each maze."),
            ("body", "- Avoid ghosts! Each hit costs a life."),
            ("body", "- Power Pellets let you eat ghosts."),
            ("body", "- Beat all 10 levels before time runs out."),
            ("gap", ""),
            ("heading", "EARN POINTS"),
            ("body", "- Pac-Dot: +10 points"),
            ("body", "- Power Pellet: +50 points"),
            ("body", "- Ghost: +200 points"),
            ("gap", ""),
            ("center", "GOOD LUCK, PLAYER!"),
        ]

        draw_items: list[tuple[pygame.Surface, pygame.Rect]] = []
        left_x = panel_rect.left + 45
        y = panel_rect.top + 32

        for kind, text in lines:
            if kind == "gap":
                y = y + 16
            elif kind == "heading":
                surf = heading_font.render(text, True, CYAN)
                rect = surf.get_rect(topleft=(left_x, y))
                draw_items.append((surf, rect))
                y = y + 34
            elif kind == "body":
                surf = body_font.render(text, True, "WHITE")
                rect = surf.get_rect(topleft=(left_x, y))
                draw_items.append((surf, rect))
                y = y + 28
            elif kind == "center":
                surf = heading_font.render(text, True, "YELLOW")
                rect = surf.get_rect(center=(WIDTH // 2, y + 18))
                draw_items.append((surf, rect))

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"
                if (
                    event.type == pygame.KEYDOWN
                    and event.key == pygame.K_ESCAPE
                ):
                    return "Menu"

            self.screen.blit(sub_background, (0, 0))
            self.screen.blit(title_surf, title_rect)
            self.screen.blit(panel_bg, panel_rect.topleft)
            pygame.draw.rect(self.screen, CYAN, panel_rect, width=2)

            for surface, rect in draw_items:
                self.screen.blit(surface, rect)

            self.screen.blit(footer_surf, footer_rect)
            pygame.display.update()
            self.clock.tick(60)

    def show_game_placeholder(self) -> str:
        """Render the temporary placeholder game screen."""
        title = font.render("GAME SCREEN", True, "YELLOW")
        title_rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 2))
        back_hint = font_trailer.render("ESC: Back to Menu", True, LIGHT_GRAY)
        back_rect = back_hint.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    return "Menu"

            self.screen.fill("BLACK")
            self.screen.blit(title, title_rect)
            self.screen.blit(back_hint, back_rect)
            pygame.display.update()
            self.clock.tick(60)

    def run(self) -> None:
        """Run the menu navigation state loop until Exit is chosen."""
        state = "Menu"
        while state != "Exit":
            if state == "Menu":
                state = self.show_main_menu()
            elif state == "View Highscores":
                state = self.show_view_highscores()
            elif state == "Start Game":
                state = self.show_game_placeholder()
            elif state == "Instructions":
                state = self.show_instructions()


def main() -> None:
    """Initialize dependencies and run MainMenu standalone."""
    pygame.init()
    highscore_manager = HighscoreManager("pacman/highscores.txt")
    menu = MainMenu(screen, clock, highscore_manager)
    menu.run()
    pygame.quit()


if __name__ == "__main__":
    main()
