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

highscore_manager = HighscoreManager("pacman/highscores.txt")

pygame.init()


def draw_triangle(surface, color, rect):
    tip = (rect.left - 12, rect.centery)
    top_corner = (rect.left - 26, rect.centery - 9)
    bottom_corner = (rect.left - 26, rect.centery + 9)
    pygame.draw.polygon(surface, color, [tip, top_corner, bottom_corner])


def wrap_text(text, font, max_width):
<<<<<<< HEAD
    """splits a long paragraph into a list of shorter lines so your instructions stay inside the panel"""
=======
>>>>>>> 8c3764dc771ec79d398e39dbd185207f3412b596
    words = text.split()
    lines = []
    current_line = ""

    for word in words:
        if current_line == "":
            test_line = word
        else:
            test_line = current_line + " " + word

        if font.size(test_line)[0] <= max_width:
            current_line = test_line
        else:
            if current_line != "":
                lines.append(current_line)
            current_line = word

    if current_line != "":
        lines.append(current_line)

    return lines


<<<<<<< HEAD
=======

>>>>>>> 8c3764dc771ec79d398e39dbd185207f3412b596
icon = pygame.image.load("pacman/assets/icons/pac_man_icon.png")
pygame.display.set_icon(icon)
pygame.display.set_caption("PacMan")

# Load background first and compute downscaled window size
SCALE = 0.75
<<<<<<< HEAD
raw_background = pygame.image.load("pacman/assets/backgrounds/primary_background.jpg")
=======
raw_background = pygame.image.load("pacman/assets/backgrounds/PacMan_Menu.jpeg")
>>>>>>> 8c3764dc771ec79d398e39dbd185207f3412b596
WIDTH = int(raw_background.get_width() * SCALE)
HEIGHT = int(raw_background.get_height() * SCALE)

# Create the smaller window and scale the background to match
screen = pygame.display.set_mode((WIDTH, HEIGHT))
background = pygame.transform.smoothscale(raw_background, (WIDTH, HEIGHT))
clock = pygame.time.Clock()

<<<<<<< HEAD
# Scale fonts and positions to match the new window size
font = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", int(48 * SCALE))
font_trailer = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Regular.ttf", 12)

raw_sub_background = pygame.image.load("pacman/assets/backgrounds/second_background.jpg")
=======
# 3. Scale fonts and positions to match the new window size
font = pygame.font.Font("/home/ayoub/PacMan/pacman/assets/Orbitron/static/Orbitron-Bold.ttf", int(36 * SCALE))
font_trailer = pygame.font.Font("/home/ayoub/PacMan/pacman/assets/Orbitron/static/Orbitron-Regular.ttf", 12)

raw_sub_background = pygame.image.load("pacman/assets/backgrounds/Background.png")
>>>>>>> 8c3764dc771ec79d398e39dbd185207f3412b596
sub_background = pygame.transform.smoothscale(raw_sub_background, (WIDTH, HEIGHT))

raw_inst_background = pygame.image.load("pacman/assets/backgrounds/backg_inst.jpg")
inst_background = pygame.transform.smoothscale(raw_inst_background, (WIDTH, HEIGHT))

LIGHT_GRAY = (200, 200, 200)

play_text = font.render("Start Game", True, "WHITE")
play_rect = play_text.get_rect(center=(WIDTH // 2, int(620 * SCALE)))

score_text = font.render("View Highscores", True, "WHITE")
score_rect = score_text.get_rect(center=(WIDTH // 2, int(700 * SCALE)))

instructions_text = font.render("Instructions", True, "WHITE")
instructions_rect = instructions_text.get_rect(center=(WIDTH // 2, int(780 * SCALE)))

quit_text = font.render("Exit", True, "WHITE")
quit_rect = quit_text.get_rect(center=(WIDTH // 2, int(860 * SCALE)))

manual_menu_text = font_trailer.render("UP/DOWN: Navigate   |   ENTER: Select   |   ESC: Quit", True, LIGHT_GRAY)
manual_menu_rect = manual_menu_text.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

manual_other_text = font_trailer.render("ESC: Back to Menu", True, LIGHT_GRAY)
manual_other_rect = manual_other_text.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

def show_main_menu(screen, clock):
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

            if event.type == pygame.MOUSEMOTION:
                if play_rect.collidepoint(event.pos):
                    selected_option = "Start Game"
                elif score_rect.collidepoint(event.pos):
                    selected_option = "View Highscores"
                elif instructions_rect.collidepoint(event.pos):
                    selected_option = "Instructions"
                elif quit_rect.collidepoint(event.pos):
                    selected_option = "Exit"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if play_rect.collidepoint(event.pos):
                    return "Start Game"
                elif score_rect.collidepoint(event.pos):
                    return "View Highscores"
                elif instructions_rect.collidepoint(event.pos):
                    return "Instructions"
                elif quit_rect.collidepoint(event.pos):
                    return "Exit"

        screen.blit(background, (0, 0))
        screen.blit(play_text, play_rect)
        screen.blit(score_text, score_rect)
        screen.blit(instructions_text, instructions_rect)
        screen.blit(quit_text, quit_rect)
        screen.blit(manual_menu_text, manual_menu_rect)

        if selected_option == "Start Game":
            draw_triangle(screen, "YELLOW", play_rect)
        elif selected_option == "View Highscores":
            draw_triangle(screen, "YELLOW", score_rect)
        elif selected_option == "Instructions":
            draw_triangle(screen, "YELLOW", instructions_rect)
        elif selected_option == "Exit":
            draw_triangle(screen, "YELLOW", quit_rect)

        pygame.display.update()
        clock.tick(60)


def show_view_highscores(screen: pygame.Surface, clock: pygame.time.Clock, highscore_manager: HighscoreManager) -> str:
    CYAN = (0, 230, 255)
    GOLD = (255, 215, 0)
    SILVER = (210, 220, 230)
    BRONZE = (215, 140, 75)

    header_font = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", 22)
    row_font = pygame.font.Font("pacman/assets/TextFont/Montserrat/static/Montserrat-Medium.ttf", 20)

    # 1. Fetch current Top 10 entries
    entries = highscore_manager.get_top_scores()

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
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "Menu"

        screen.blit(sub_background, (0, 0))
        screen.blit(title_surf, title_rect)
        screen.blit(panel_bg, panel_rect.topleft)
        pygame.draw.rect(screen, CYAN, panel_rect, width=2)

        if show_divider:
            pygame.draw.line(screen, CYAN, (panel_rect.left + 40, divider_y), (panel_rect.right - 40, divider_y), 1)

        for surface, rect in draw_items:
            screen.blit(surface, rect)

        screen.blit(footer_surf, footer_rect)
        pygame.display.update()
        clock.tick(60)


def show_instructions(screen: pygame.Surface, clock: pygame.time.Clock) -> str:
    CYAN = (0, 230, 255)
    DARK_GRAY = (60, 60, 60)

    heading_font = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", 22)
    body_font = pygame.font.Font("pacman/assets/TextFont/Montserrat/static/Montserrat-Medium.ttf", 18)

    title = font.render("HOW TO PLAY", True, "YELLOW")
    title_rect = title.get_rect(center=(WIDTH // 2, 75))

    footer_text = font_trailer.render("UP/DOWN or WHEEL: Scroll   |   ESC: Back to Menu", True, LIGHT_GRAY)
    footer_rect = footer_text.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

    # 1. Match the exact size and position of the Highscores box
    panel_width = 760
    panel_height = 560
    view_rect = pygame.Rect((WIDTH - panel_width) // 2, 140, panel_width, panel_height)

    padding = 30
    scrollbar_width = 10
    text_max_width = view_rect.width - (padding * 2) - scrollbar_width - 12

    panel_bg = pygame.Surface(view_rect.size)
    panel_bg.fill("BLACK")
    panel_bg.set_alpha(175)

    # 2. Instructions content
    sections = [
        ("heading", "YOUR MISSION"),
        (
            "body",
            "Navigate the maze, collect every Pac-Dot, avoid the ghosts, "
            "and complete all 10 levels. Can you achieve the highest score?",
        ),
        ("heading", "CONTROLS"),
        ("body", "- Arrow Keys: Move Pac-Man."),
        ("body", "- WASD: Alternative movement."),
        ("body", "- P / ESC: Pause or resume the game."),
        ("body", "- ENTER: Confirm selections."),
        ("heading", "GAME RULES"),
        ("body", "1. Collect the Dots: Clear the maze by collecting Pac-Dots."),
        (
            "body",
            "2. Avoid the Ghosts: Don't let ghosts catch you. "
            "Each collision costs a life.",
        ),
        (
            "body",
            "3. Power Up: Collect Power Pellets to temporarily turn the "
            "tables and eat ghosts.",
        ),
        (
            "body",
            "4. Beat the Clock: Complete the maze before time runs out.",
        ),
        ("heading", "EARN POINTS"),
        ("body", "- Pac-Dot: +10 points"),
        ("body", "- Power Pellet: +50 points"),
        ("body", "- Ghost: +200 points"),
        ("heading", "LIVES & VICTORY"),
        (
            "body",
            "You have a limited number of lives. Lose them all and your run "
            "ends. Complete all 10 levels to claim victory.",
        ),
        ("heading", "YOUR CHALLENGE"),
        (
            "body",
            "Survive, score higher, and make it onto the TOP 10 LEADERBOARD.",
        ),
        ("center", "GOOD LUCK, PLAYER!"),
    ]

    # 3. Pre-render every wrapped line and calculate total height
    rendered_lines = []
    cursor_y = padding

    for kind, text in sections:
        if kind == "heading":
            cursor_y += 14
            text_surface = heading_font.render(text, True, CYAN)
            rendered_lines.append((text_surface, padding, cursor_y))
            cursor_y += text_surface.get_height() + 8

        elif kind == "body":
            wrapped_lines = wrap_text(text, body_font, text_max_width)
            for line in wrapped_lines:
                text_surface = body_font.render(line, True, "WHITE")
                rendered_lines.append((text_surface, padding, cursor_y))
                cursor_y += text_surface.get_height() + 6

        elif kind == "center":
            cursor_y += 18
            text_surface = heading_font.render(text, True, "YELLOW")
            center_x = (view_rect.width - scrollbar_width - text_surface.get_width()) // 2
            rendered_lines.append((text_surface, center_x, cursor_y))
            cursor_y += text_surface.get_height() + padding

    # 4. Blit all pre-rendered lines onto one tall transparent surface
    total_height = max(view_rect.height, cursor_y)
    content_surface = pygame.Surface((view_rect.width, total_height), pygame.SRCALPHA)

    for text_surface, x, y in rendered_lines:
        content_surface.blit(text_surface, (x, y))

    # 5. Scroll state
    scroll_y = 0
    max_scroll = max(0, total_height - view_rect.height)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Exit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "Menu"
            if event.type == pygame.MOUSEWHEEL:
                scroll_y -= event.y * 30

        # Smooth keyboard scrolling while holding UP or DOWN
        keys = pygame.key.get_pressed()
        if keys[pygame.K_DOWN]:
            scroll_y += 6
        if keys[pygame.K_UP]:
            scroll_y -= 6

        # Keep scroll_y within valid bounds
        if scroll_y < 0:
            scroll_y = 0
        if scroll_y > max_scroll:
            scroll_y = max_scroll

        # --- DRAWING ---
        screen.blit(sub_background, (0, 0))
        screen.blit(title, title_rect)
        screen.blit(panel_bg, view_rect.topleft)
        pygame.draw.rect(screen, CYAN, view_rect, width=2)

        # Draw only the visible slice of the tall text surface
        visible_slice = pygame.Rect(0, scroll_y, view_rect.width, view_rect.height)
        screen.blit(content_surface, view_rect.topleft, visible_slice)

        # Draw the scrollbar when content is taller than the box
        if max_scroll > 0:
            track_rect = pygame.Rect(view_rect.right - scrollbar_width - 8, view_rect.top + 10, scrollbar_width, view_rect.height - 20)
            pygame.draw.rect(screen, DARK_GRAY, track_rect, border_radius=4)

            thumb_ratio = view_rect.height / total_height
            thumb_height = max(24, int(track_rect.height * thumb_ratio))
            scroll_ratio = scroll_y / max_scroll
            thumb_y = track_rect.top + int((track_rect.height - thumb_height) * scroll_ratio)

            thumb_rect = pygame.Rect(track_rect.left, thumb_y, scrollbar_width, thumb_height)
            pygame.draw.rect(screen, "YELLOW", thumb_rect, border_radius=4)

        screen.blit(footer_text, footer_rect)
        pygame.display.update()
        clock.tick(60)


def show_game_placeholder(screen, clock):
    title = font.render("GAME SCREEN", True, "YELLOW")
    title_rect = title.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    back_hint = font_trailer.render("ESC: Back to Menu", True, LIGHT_GRAY)
    back_rect = back_hint.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Exit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "Menu"

        screen.fill("BLACK")
        screen.blit(title, title_rect)
        screen.blit(back_hint, back_rect)
        pygame.display.update()
        clock.tick(60)




def show_instructions(screen, clock):
    CYAN = (0, 220, 255)
    DARK_GRAY = (60, 60, 60)

    heading_font = pygame.font.Font("/home/ayoub/PacMan/pacman/assets/Orbitron/static/Orbitron-Bold.ttf", 18)
    body_font = pygame.font.Font("/home/ayoub/PacMan/pacman/assets/Orbitron/static/Orbitron-Medium.ttf", 14)

    title = font.render("HOW TO PLAY", True, "YELLOW")
    title_rect = title.get_rect(center=(WIDTH // 2, int(100 * SCALE)))

    footer_text = font_trailer.render("UP/DOWN or WHEEL: Scroll   |   ESC: Back to Menu", True, LIGHT_GRAY)
    footer_rect = footer_text.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

    # 1. Define the visible panel area
    view_rect = pygame.Rect(60, 130, WIDTH - 120, HEIGHT - 200)
    padding = 20
    scrollbar_width = 10
    text_max_width = view_rect.width - (padding * 2) - scrollbar_width - 12

    panel_bg = pygame.Surface(view_rect.size)
    panel_bg.fill("BLACK")
    panel_bg.set_alpha(170)

    # 2. Instructions content
    sections = [
        ("heading", "YOUR MISSION"),
        (
            "body",
            "Navigate the maze, collect every Pac-Dot, avoid the ghosts, "
            "and complete all 10 levels. Can you achieve the highest score?",
        ),
        ("heading", "CONTROLS"),
        ("body", "- Arrow Keys: Move Pac-Man."),
        ("body", "- WASD: Alternative movement."),
        ("body", "- P / ESC: Pause or resume the game."),
        ("body", "- ENTER: Confirm selections."),
        ("heading", "GAME RULES"),
        ("body", "1. Collect the Dots: Clear the maze by collecting Pac-Dots."),
        (
            "body",
            "2. Avoid the Ghosts: Don't let ghosts catch you. "
            "Each collision costs a life.",
        ),
        (
            "body",
            "3. Power Up: Collect Power Pellets to temporarily turn the "
            "tables and eat ghosts.",
        ),
        (
            "body",
            "4. Beat the Clock: Complete the maze before time runs out.",
        ),
        ("heading", "EARN POINTS"),
        ("body", "- Pac-Dot: +10 points"),
        ("body", "- Power Pellet: +50 points"),
        ("body", "- Ghost: +200 points"),
        ("heading", "LIVES & VICTORY"),
        (
            "body",
            "You have a limited number of lives. Lose them all and your run "
            "ends. Complete all 10 levels to claim victory.",
        ),
        ("heading", "YOUR CHALLENGE"),
        (
            "body",
            "Survive, score higher, and make it onto the TOP 10 LEADERBOARD.",
        ),
        ("center", "GOOD LUCK, PLAYER!"),
    ]

    # 3. Pre-render every wrapped line and calculate total height
    rendered_lines = []
    cursor_y = padding

    for kind, text in sections:
        if kind == "heading":
            cursor_y += 14
            text_surface = heading_font.render(text, True, CYAN)
            rendered_lines.append((text_surface, padding, cursor_y))
            cursor_y += text_surface.get_height() + 8

        elif kind == "body":
            wrapped_lines = wrap_text(text, body_font, text_max_width)
            for line in wrapped_lines:
                text_surface = body_font.render(line, True, "WHITE")
                rendered_lines.append((text_surface, padding, cursor_y))
                cursor_y += text_surface.get_height() + 6

        elif kind == "center":
            cursor_y += 18
            text_surface = heading_font.render(text, True, "YELLOW")
            center_x = (view_rect.width - scrollbar_width - text_surface.get_width()) // 2
            rendered_lines.append((text_surface, center_x, cursor_y))
            cursor_y += text_surface.get_height() + padding

    # 4. Blit all pre-rendered lines onto one tall transparent surface
    total_height = max(view_rect.height, cursor_y)
    content_surface = pygame.Surface((view_rect.width, total_height), pygame.SRCALPHA)

    for text_surface, x, y in rendered_lines:
        content_surface.blit(text_surface, (x, y))

    # 5. Scroll state
    scroll_y = 0
    max_scroll = max(0, total_height - view_rect.height)

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Exit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "Menu"
            if event.type == pygame.MOUSEWHEEL:
                scroll_y -= event.y * 30

        # Smooth keyboard scrolling while holding UP or DOWN
        keys = pygame.key.get_pressed()
        if keys[pygame.K_DOWN]:
            scroll_y += 6
        if keys[pygame.K_UP]:
            scroll_y -= 6

        # Keep scroll_y within valid bounds
        if scroll_y < 0:
            scroll_y = 0
        if scroll_y > max_scroll:
            scroll_y = max_scroll

        # --- DRAWING ---
        screen.blit(sub_background, (0, 0))
        screen.blit(title, title_rect)
        screen.blit(panel_bg, view_rect.topleft)
        pygame.draw.rect(screen, CYAN, view_rect, 2)

        # Draw only the visible slice of the tall text surface
        visible_slice = pygame.Rect(0, scroll_y, view_rect.width, view_rect.height)
        screen.blit(content_surface, view_rect.topleft, visible_slice)

        # Draw the scrollbar when content is taller than the box
        if max_scroll > 0:
            track_rect = pygame.Rect(view_rect.right - scrollbar_width - 6, view_rect.top + 8, scrollbar_width, view_rect.height - 16)
            pygame.draw.rect(screen, DARK_GRAY, track_rect, border_radius=4)

            thumb_ratio = view_rect.height / total_height
            thumb_height = max(24, int(track_rect.height * thumb_ratio))
            scroll_ratio = scroll_y / max_scroll
            thumb_y = track_rect.top + int((track_rect.height - thumb_height) * scroll_ratio)

            thumb_rect = pygame.Rect(track_rect.left, thumb_y, scrollbar_width, thumb_height)
            pygame.draw.rect(screen, "YELLOW", thumb_rect, border_radius=4)

        screen.blit(footer_text, footer_rect)
        pygame.display.update()
        clock.tick(60)

state = "Menu"
while state != "Exit":
    if state == "Menu":
        state = show_main_menu(screen, clock)
    elif state == "View Highscores":
        state = show_view_highscores(screen, clock, highscore_manager)
    elif state == "Start Game":
        state = show_game_placeholder(screen, clock)
    elif state == "Instructions":
        state = show_instructions(screen, clock)

pygame.quit()