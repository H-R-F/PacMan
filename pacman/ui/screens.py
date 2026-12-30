"""
Game Over & Victory Screens with Highscore Input.

Responsibility (aelmeski):
- Render Game Over Screen:
  * Display final achieved score.
  * Interactive text input prompt for player name
    (restricted to 10 alphanumeric chars).
  * Save highscore and navigate back to Main Menu.
- Render Victory Screen:
  * Display final score and congratulatory victory message.
  * Interactive text input prompt for player name.
  * Save highscore and navigate back to Main Menu.
"""

import pygame

from pacman.highscore.manager import HighscoreManager
from pacman.ui.assets import *


class EndScreen:
    """Manage and render Game Over and Victory screens with score entry."""

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock, highscore_manager: HighscoreManager) -> None:
        """Initialize EndScreen with display surface, clock, and highscores."""
        self.screen: pygame.Surface = screen
        self.clock: pygame.time.Clock = clock
        self.highscore_manager: HighscoreManager = highscore_manager

    def draw_triangle(self, color: tuple[int, int, int] | str, rect: pygame.Rect) -> None:
        """Draw the selection triangle cursor to the left of an option."""
        tip = (rect.left - 12, rect.centery)
        top_corner = (rect.left - 26, rect.centery - 9)
        bottom_corner = (rect.left - 26, rect.centery + 9)
        pygame.draw.polygon(self.screen, color, [tip, top_corner, bottom_corner])

    def show_end_screen(self, final_score: int, is_victory: bool) -> str:
        """Render the Game Over or Victory screen and return next action."""
        # 1. Theme setup (Victory vs Game Over)
        if is_victory:
            title_text = "VICTORY!"
            title_color: tuple[int, int, int] = GREEN
            border_color: tuple[int, int, int] = CYAN
        else:
            title_text = "GAME OVER"
            title_color = RED
            border_color = RED

        title_surf = font.render(title_text, True, title_color)
        title_rect = title_surf.get_rect(center=(WIDTH // 2, 75))

        # 2. Match the exact 760x560 centered box from Highscores/Instructions
        panel_width = 760
        panel_height = 560
        panel_rect = pygame.Rect((WIDTH - panel_width) // 2, 140, panel_width, panel_height)

        panel_bg = pygame.Surface(panel_rect.size)
        panel_bg.fill("BLACK")
        panel_bg.set_alpha(175)

        # 3. Pre-render static score header elements
        made_top_10 = self.highscore_manager.is_high_score(final_score)
        divider_line_y = panel_rect.top + 195

        congrats_surf: pygame.Surface | None = None
        congrats_rect: pygame.Rect | None = None
        if is_victory:
            congrats_surf = body_font_instr.render("CONGRATULATIONS! YOU CLEARED ALL LEVELS!", True, GREEN)
            congrats_rect = congrats_surf.get_rect(center=(WIDTH // 2, panel_rect.top + 55))
            score_y = panel_rect.top + 115
            badge_y = panel_rect.top + 160
        else:
            score_y = panel_rect.top + 85
            badge_y = panel_rect.top + 140

        score_surf = heading_font_instr.render(f"FINAL SCORE: {final_score}", True, "WHITE")
        score_rect = score_surf.get_rect(center=(WIDTH // 2, score_y))

        badge_surf = small_font_instr.render("NEW TOP 10 SCORE!", True, GREEN)
        badge_rect = badge_surf.get_rect(center=(WIDTH // 2, badge_y))

        prompt_surf = body_font_instr.render("ENTER YOUR NAME TO SAVE YOUR SCORE", True, "WHITE")
        prompt_rect = prompt_surf.get_rect(center=(WIDTH // 2, panel_rect.top + 248))

        input_box = pygame.Rect(0, 0, 360, 58)
        input_box.center = (WIDTH // 2, panel_rect.top + 320)

        entry_footer = font_trailer.render("TYPE NAME (1-10 CHARS)   |   ENTER: Save Score", True, LIGHT_GRAY)
        entry_footer_rect = entry_footer.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        menu_footer = font_trailer.render("UP/DOWN: Select   |   ENTER: Confirm   |   ESC: Main Menu", True, LIGHT_GRAY)
        menu_footer_rect = menu_footer.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        # 4. Interactive screen state
        mode = "NAME_ENTRY"
        typed_name = ""
        saved_name = ""
        error_message = ""

        options = ["Play Again", "View Highscores", "Main Menu"]
        selected_index = 0

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"

                if event.type != pygame.KEYDOWN:
                    continue

                if mode == "NAME_ENTRY":
                    if event.key == pygame.K_BACKSPACE:
                        typed_name = typed_name[:-1]
                        error_message = ""

                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        valid_name = self.highscore_manager.validate_name(typed_name)
                        if valid_name is None:
                            error_message = ("Use 1-10 letters, numbers, or spaces.")
                        elif self.highscore_manager.name_exists(valid_name):
                            error_message = ("Name already taken. Please enter another name.")
                        else:
                            saved = self.highscore_manager.add_score(valid_name, final_score)
                            if saved:
                                saved_name = valid_name
                                error_message = ""
                                mode = "ACTION_MENU"
                            else:
                                error_message = "Could not save score to file."

                    else:
                        char = event.unicode
                        if (len(char) == 1 and char.isascii() and (char.isalnum() or char == " ")):
                            if len(typed_name) < 10:
                                typed_name += char
                                error_message = ""

                elif mode == "ACTION_MENU":
                    if event.key == pygame.K_ESCAPE:
                        return "Menu"

                    elif event.key == pygame.K_UP:
                        if selected_index == 0:
                            selected_index = 2
                        elif selected_index == 1:
                            selected_index = 0
                        elif selected_index == 2:
                            selected_index = 1

                    elif event.key == pygame.K_DOWN:
                        if selected_index == 0:
                            selected_index = 1
                        elif selected_index == 1:
                            selected_index = 2
                        elif selected_index == 2:
                            selected_index = 0

                    elif (event.key == pygame.K_RETURN or event.key == pygame.K_KP_ENTER):
                        if selected_index == 0:
                            return "Play"
                        elif selected_index == 1:
                            return "View Highscores"
                        elif selected_index == 2:
                            return "Menu"

            # --- DRAWING ---
            self.screen.blit(sub_background, (0, 0))
            self.screen.blit(title_surf, title_rect)
            self.screen.blit(panel_bg, panel_rect.topleft)
            pygame.draw.rect(self.screen, border_color, panel_rect, width=2)

            if congrats_surf is not None and congrats_rect is not None:
                self.screen.blit(congrats_surf, congrats_rect)

            self.screen.blit(score_surf, score_rect)

            if made_top_10:
                self.screen.blit(badge_surf, badge_rect)

            pygame.draw.line(self.screen, border_color, (panel_rect.left + 40, divider_line_y), (panel_rect.right - 40, divider_line_y), 1)

            if mode == "NAME_ENTRY":
                self.screen.blit(prompt_surf, prompt_rect)

                box_border = RED if error_message else CYAN
                pygame.draw.rect(self.screen, (15, 20, 35), input_box)
                pygame.draw.rect(self.screen, box_border, input_box, width=2)

                # cursor
                text_surf = input_font_instr.render(typed_name + "|", True, "YELLOW")
                text_rect = text_surf.get_rect(center=input_box.center)
                self.screen.blit(text_surf, text_rect)

                count_surf = small_font_instr.render(f"{len(typed_name)} / 10", True, LIGHT_GRAY)
                count_rect = count_surf.get_rect(center=(WIDTH // 2, panel_rect.top + 372))
                self.screen.blit(count_surf, count_rect)

                if error_message:
                    err_surf = small_font_instr.render(error_message, True, RED)
                    err_rect = err_surf.get_rect(center=(WIDTH // 2, panel_rect.top + 422))
                    self.screen.blit(err_surf, err_rect)

                self.screen.blit(entry_footer, entry_footer_rect)

            elif mode == "ACTION_MENU":
                saved_surf = body_font_instr.render(f"SCORE SAVED FOR {saved_name}!", True, GREEN)
                saved_rect = saved_surf.get_rect(center=(WIDTH // 2, panel_rect.top + 248))
                self.screen.blit(saved_surf, saved_rect)

                start_y = panel_rect.top + 330
                step_y = 65

                for index in range(len(options)):
                    opt_surf = heading_font_instr.render(options[index], True, "WHITE")
                    opt_rect = opt_surf.get_rect(center=(WIDTH // 2, start_y + (index * step_y)))
                    self.screen.blit(opt_surf, opt_rect)

                    if index == selected_index:
                        self.draw_triangle("YELLOW", opt_rect)

                self.screen.blit(menu_footer, menu_footer_rect)

            pygame.display.update()
            self.clock.tick(60)

class PauseMenu:
    """Manage and render the Pause Menu over a frozen maze snapshot."""

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock) -> None:
        """Initialize PauseMenu with the display surface and clock."""
        self.screen: pygame.Surface = screen
        self.clock: pygame.time.Clock = clock

    def draw_triangle(self, color: tuple[int, int, int] | str, rect: pygame.Rect) -> None:
        """Draw the selection triangle cursor to the left of an option."""
        tip = (rect.left - 12, rect.centery)
        top_corner = (rect.left - 26, rect.centery - 9)
        bottom_corner = (rect.left - 26, rect.centery + 9)
        pygame.draw.polygon(self.screen, color, [tip, top_corner, bottom_corner])

    def show_pause_menu(self, frozen_frame: pygame.Surface) -> str:
        """Render the Pause Menu over frozen_frame and return next action."""
        # 1. Dark see-through layer covering the frozen maze
        overlay = pygame.Surface((WIDTH, HEIGHT))
        overlay.fill("BLACK")
        overlay.set_alpha(160)

        # 2. Centered panel box (matching EndScreen's black transparent style)
        panel_width = 600
        panel_height = 520
        panel_rect = pygame.Rect(0, 0, panel_width, panel_height)
        panel_rect.center = (WIDTH // 2, HEIGHT // 2)

        panel_bg = pygame.Surface(panel_rect.size)
        panel_bg.fill("BLACK")
        panel_bg.set_alpha(190)

        # 3. Pre-render static title and footer
        title_surf = font.render("PAUSED", True, "YELLOW")
        title_rect = title_surf.get_rect(center=(WIDTH // 2, panel_rect.top + 75))
        divider_line_y = panel_rect.top + 145

        footer = font_trailer.render("UP/DOWN: Select   |   ENTER: Confirm   |   P/ESC: Resume", True, LIGHT_GRAY)
        footer_rect = footer.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

        # 4. Menu options and starting cursor position
        options = ["Resume", "Restart", "Main Menu", "Instructions"]
        selected_index = 0

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"

                if event.type != pygame.KEYDOWN:
                    continue

                # Pressing P or ESC again resumes the game immediately
                if event.key == pygame.K_p or event.key == pygame.K_ESCAPE:
                    return "Resume"

                elif event.key == pygame.K_UP or event.key == pygame.K_w:
                    if selected_index == 0:
                        selected_index = 3
                    elif selected_index == 1:
                        selected_index = 0
                    elif selected_index == 2:
                        selected_index = 1
                    elif selected_index == 3:
                        selected_index = 2

                elif event.key == pygame.K_DOWN or event.key == pygame.K_s:
                    if selected_index == 0:
                        selected_index = 1
                    elif selected_index == 1:
                        selected_index = 2
                    elif selected_index == 2:
                        selected_index = 3
                    elif selected_index == 3:
                        selected_index = 0

                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    if selected_index == 0:
                        return "Resume"
                    elif selected_index == 1:
                        return "Restart"
                    elif selected_index == 2:
                        return "Menu"
                    elif selected_index == 3:
                        return "Instructions"

            # DRAWING (back to front)
            self.screen.blit(frozen_frame, (0, 0))
            self.screen.blit(overlay, (0, 0))

            self.screen.blit(panel_bg, panel_rect.topleft)
            pygame.draw.rect(self.screen, CYAN, panel_rect, width=2)

            self.screen.blit(title_surf, title_rect)
            pygame.draw.line(self.screen, CYAN, (panel_rect.left + 40, divider_line_y), (panel_rect.right - 40, divider_line_y), 1)

            start_y = panel_rect.top + 225
            step_y = 70

            for index in range(len(options)):
                opt_surf = heading_font_instr.render(options[index], True, LIGHT_GRAY)
                opt_rect = opt_surf.get_rect(center=(WIDTH // 2, start_y + (index * step_y)))
                self.screen.blit(opt_surf, opt_rect)

                if index == selected_index:
                    self.draw_triangle("YELLOW", opt_rect)

            self.screen.blit(footer, footer_rect)

            pygame.display.update()
            self.clock.tick(60)
