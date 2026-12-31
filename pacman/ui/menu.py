import pygame
from pacman.highscore.manager import HighscoreManager
from pacman.ui.assets import *


class MainMenu:
    """Manage and render the Main Menu, Highscores, and Instructions views"""

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock, highscore_manager: HighscoreManager) -> None:
        "Initialize the screen & the clock & the score manager"
        self.screen: pygame.Surface = screen
        self.clock: pygame.time.Clock = clock
        self.highscore_manager: HighscoreManager = highscore_manager

    def show_main_menu(self) -> str:
        """Render the main menu options and return the selected action"""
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
                draw_triangle("YELLOW", play_rect)
            elif selected_option == "View Highscores":
                draw_triangle("YELLOW", score_rect)
            elif selected_option == "Instructions":
                draw_triangle("YELLOW", instructions_rect)
            elif selected_option == "Exit":
                draw_triangle("YELLOW", quit_rect)

            pygame.display.update()
            self.clock.tick(60)

    def show_view_highscores(self) -> str:
        """Render highscores screen and return next state"""
        top_score_entries = self.highscore_manager.get_top_scores()

        page_title_surface = font.render("HIGHSCORES", True, "YELLOW")
        page_title_rect = page_title_surface.get_rect(center=(WIDTH // 2, 75))

        panel_background = pygame.Surface(panel_rect.size)
        panel_background.fill("BLACK")
        panel_background.set_alpha(150)

        empty_message_surface = header_font.render("NO SCORES YET", True, LIGHT_GRAY)
        empty_message_rect = empty_message_surface.get_rect(center=panel_rect.center)

        rank_column_x = panel_rect.left + 60
        name_column_x = panel_rect.left + 220
        score_column_x = panel_rect.right - 60

        column_header_y = panel_rect.top + 28
        header_divider_y = column_header_y + 40
        divider_left_x = panel_rect.left + 40
        divider_right_x = panel_rect.right - 40

        rank_header_surface = header_font.render("RANK", True, CYAN)
        name_header_surface = header_font.render("NAME", True, CYAN)
        score_header_surface = header_font.render("SCORE", True, CYAN)

        rank_header_rect = rank_header_surface.get_rect(topleft=(rank_column_x, column_header_y))
        name_header_rect = name_header_surface.get_rect(topleft=(name_column_x, column_header_y))
        score_header_rect = score_header_surface.get_rect(topright=(score_column_x, column_header_y))

        first_row_y = header_divider_y + 22
        row_spacing = 44
        max_scores_to_show = 10

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    return "Menu"

            self.screen.blit(sub_background, (0, 0))
            self.screen.blit(page_title_surface, page_title_rect)
            self.screen.blit(panel_background, panel_rect.topleft)
            pygame.draw.rect(self.screen, CYAN, panel_rect, width=2)

            if len(top_score_entries) == 0:
                self.screen.blit(empty_message_surface, empty_message_rect)
            else:
                # Column headers
                self.screen.blit(rank_header_surface, rank_header_rect)
                self.screen.blit(name_header_surface, name_header_rect)
                self.screen.blit(score_header_surface, score_header_rect)

                # Divider line under headers
                pygame.draw.line(self.screen, CYAN, (divider_left_x, header_divider_y), (divider_right_x, header_divider_y), 1)

                # Top 10 score rows
                for row_index in range(len(top_score_entries)):
                    if row_index >= max_scores_to_show:
                        break

                    score_entry = top_score_entries[row_index]
                    rank_number = row_index + 1
                    current_row_y = first_row_y + (row_index * row_spacing)

                    if rank_number == 1:
                        row_text_color = GOLD
                    elif rank_number == 2:
                        row_text_color = SILVER
                    elif rank_number == 3:
                        row_text_color = BRONZE
                    else:
                        row_text_color = "WHITE"

                    rank_text_surface = row_font.render(f"#{rank_number}", True, row_text_color)
                    name_text_surface = row_font.render(score_entry.name, True, row_text_color)
                    score_text_surface = row_font.render(str(score_entry.score), True, row_text_color)

                    rank_text_rect = rank_text_surface.get_rect(topleft=(rank_column_x, current_row_y))
                    name_text_rect = name_text_surface.get_rect(topleft=(name_column_x, current_row_y))
                    score_text_rect = score_text_surface.get_rect(topright=(score_column_x, current_row_y))

                    self.screen.blit(rank_text_surface, rank_text_rect)
                    self.screen.blit(name_text_surface, name_text_rect)
                    self.screen.blit(score_text_surface, score_text_rect)

            self.screen.blit(footer_surf, footer_rect)
            pygame.display.update()
            self.clock.tick(60)

    def show_instructions(self) -> str:
        """Render instructions screen and return next state"""
        page_title_surface = font.render("HOW TO PLAY", True, "YELLOW")
        page_title_rect = page_title_surface.get_rect(center=(WIDTH // 2, 75))

        panel_background = pygame.Surface(panel_rect.size)
        panel_background.fill("BLACK")
        panel_background.set_alpha(175)

        text_left_x = panel_rect.left + 45
        heading_line_height = 34
        bullet_line_height = 28
        section_gap = 16

        controls_heading_surface = heading_font.render("CONTROLS", True, CYAN)
        controls_lines = [
            "- Arrow Keys / WASD: Move Pac-Man",
            "- P / ESC: Pause or resume the game",
            "- ENTER: Confirm selections",
        ]

        rules_heading_surface = heading_font.render("GAME RULES", True, CYAN)
        rules_lines = [
            "- Eat all Pac-Dots to clear each maze.",
            "- Avoid ghosts! Each hit costs a life.",
            "- Power Pellets let you eat ghosts.",
            "- Beat all 10 levels before time runs out.",
        ]

        points_heading_surface = heading_font.render("EARN POINTS", True, CYAN)
        points_lines = [
            "- Pac-Dot: +10 points",
            "- Power Pellet: +50 points",
            "- Ghost: +200 points",
        ]

        closing_message_surface = heading_font.render("GOOD LUCK, PLAYER!", True, "YELLOW")

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"
                if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                    return "Menu"

            self.screen.blit(sub_background, (0, 0))
            self.screen.blit(page_title_surface, page_title_rect)
            self.screen.blit(panel_background, panel_rect.topleft)
            pygame.draw.rect(self.screen, CYAN, panel_rect, width=2)

            current_y = panel_rect.top + 32

            self.screen.blit(controls_heading_surface, (text_left_x, current_y))
            current_y += heading_line_height

            for control_line in controls_lines:
                control_text_surface = body_font.render(control_line, True, "WHITE")
                self.screen.blit(control_text_surface, (text_left_x, current_y))
                current_y += bullet_line_height

            current_y += section_gap

            self.screen.blit(rules_heading_surface, (text_left_x, current_y))
            current_y += heading_line_height

            for rule_line in rules_lines:
                rule_text_surface = body_font.render(rule_line, True, "WHITE")
                self.screen.blit(rule_text_surface, (text_left_x, current_y))
                current_y += bullet_line_height

            current_y += section_gap

            self.screen.blit(points_heading_surface, (text_left_x, current_y))
            current_y += heading_line_height

            for point_line in points_lines:
                point_text_surface = body_font.render(point_line, True, "WHITE")
                self.screen.blit(point_text_surface, (text_left_x, current_y))
                current_y += bullet_line_height

            current_y += section_gap

            closing_message_rect = closing_message_surface.get_rect(center=(WIDTH // 2, current_y + 18))
            self.screen.blit(closing_message_surface, closing_message_rect)

            self.screen.blit(footer_surf, footer_rect)
            pygame.display.update()
            self.clock.tick(60)

    def run(self) -> str:
        """Run menu navigation until the player starts the game or exits"""
        state = "Menu"
        while state != "Exit":
            if state == "Menu":
                state = self.show_main_menu()
            elif state == "View Highscores":
                state = self.show_view_highscores()
            elif state == "Instructions":
                state = self.show_instructions()
            elif state == "Start Game":
                return "Start Game"
        return "Exit"
