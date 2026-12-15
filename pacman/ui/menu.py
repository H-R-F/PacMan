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

pygame.init()


def draw_triangle(surface, color, rect):
    tip = (rect.left - 12, rect.centery)
    top_corner = (rect.left - 26, rect.centery - 9)
    bottom_corner = (rect.left - 26, rect.centery + 9)
    pygame.draw.polygon(surface, color, [tip, top_corner, bottom_corner])


icon = pygame.image.load("/home/aelmeski/Desktop/PacMan/pacman/assets/icons/pac_man_icon.png")
pygame.display.set_icon(icon)
pygame.display.set_caption("PacMan")

# 1. Load background first and compute downscaled window size
SCALE = 0.75
raw_background = pygame.image.load("/home/aelmeski/Desktop/PacMan/pacman/assets/backgrounds/PacMan_Menu.jpeg")
WIDTH = int(raw_background.get_width() * SCALE)
HEIGHT = int(raw_background.get_height() * SCALE)

# 2. Create the smaller window and scale the background to match
screen = pygame.display.set_mode((WIDTH, HEIGHT))
background = pygame.transform.smoothscale(raw_background, (WIDTH, HEIGHT))
clock = pygame.time.Clock()

# 3. Scale fonts and positions to match the new window size
font = pygame.font.Font("/home/aelmeski/Desktop/PacMan/pacman/assets/Orbitron/static/Orbitron-Bold.ttf", int(36 * SCALE))
font_trailer = pygame.font.Font("/home/aelmeski/Desktop/PacMan/pacman/assets/Orbitron/static/Orbitron-Regular.ttf", 12)

raw_sub_background = pygame.image.load("/home/aelmeski/Desktop/PacMan/pacman/assets/backgrounds/Background.png")
sub_background = pygame.transform.smoothscale(raw_sub_background, (WIDTH, HEIGHT))

LIGHT_GRAY = (200, 200, 200)

play_text = font.render("Start Game", True, "WHITE")
play_rect = play_text.get_rect(center=(WIDTH // 2, int(550 * SCALE)))

score_text = font.render("View Highscores", True, "WHITE")
score_rect = score_text.get_rect(center=(WIDTH // 2, int(620 * SCALE)))

instructions_text = font.render("Instructions", True, "WHITE")
instructions_rect = instructions_text.get_rect(center=(WIDTH // 2, int(690 * SCALE)))

quit_text = font.render("Exit", True, "WHITE")
quit_rect = quit_text.get_rect(center=(WIDTH // 2, int(760 * SCALE)))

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


def show_view_highscores(screen, clock):
    title = font.render("HIGHSCORES", True, "YELLOW")
    title_rect = title.get_rect(center=(WIDTH // 2, int(150 * SCALE)))
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Exit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "Menu"

        screen.blit(sub_background, (0, 0))
        screen.blit(title, title_rect)
        screen.blit(manual_other_text, manual_other_rect)
        pygame.display.update()
        clock.tick(60)


def show_instructions(screen, clock):
    title = font.render("INSTRUCTIONS", True, "YELLOW")
    title_rect = title.get_rect(center=(WIDTH // 2, int(150 * SCALE)))

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return "Exit"
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                return "Menu"

        screen.blit(sub_background, (0, 0))
        screen.blit(title, title_rect)
        screen.blit(manual_other_text, manual_other_rect)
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


state = "Menu"
while state != "Exit":
    if state == "Menu":
        state = show_main_menu(screen, clock)
    elif state == "View Highscores":
        state = show_view_highscores(screen, clock)
    elif state == "Start Game":
        state = show_game_placeholder(screen, clock)
    elif state == "Instructions":
        state = show_instructions(screen, clock)

pygame.quit()
