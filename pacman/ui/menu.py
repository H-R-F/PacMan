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


icon = pygame.image.load("/home/ayoub/PacMan/pacman/assets/icons/pac_man_icon.png")
pygame.display.set_icon(icon)
pygame.display.set_caption("PacMan")

# 1. Load background first and compute downscaled window size
SCALE = 0.75
raw_background = pygame.image.load("/home/ayoub/PacMan/pacman/assets/backgrounds/PacMan_Menu.jpeg")
WIDTH = int(raw_background.get_width() * SCALE)
HEIGHT = int(raw_background.get_height() * SCALE)

# 2. Create the smaller window and scale the background to match
screen = pygame.display.set_mode((WIDTH, HEIGHT))
background = pygame.transform.smoothscale(raw_background, (WIDTH, HEIGHT))
clock = pygame.time.Clock()

# 3. Scale fonts and positions to match the new window size
font = pygame.font.Font("/home/ayoub/PacMan/pacman/assets/Orbitron/static/Orbitron-Bold.ttf", int(36 * SCALE))
font_trailer = pygame.font.Font("/home/ayoub/PacMan/pacman/assets/Orbitron/static/Orbitron-Regular.ttf", 12)

LIGHT_GRAY = (200, 200, 200)

play_text = font.render("Start Game", True, "WHITE")
play_rect = play_text.get_rect(center=(WIDTH // 2, int(550 * SCALE)))

score_text = font.render("View Highscores", True, "WHITE")
score_rect = score_text.get_rect(center=(WIDTH // 2, int(620 * SCALE)))

instructions_text = font.render("Instructions", True, "WHITE")
instructions_rect = instructions_text.get_rect(center=(WIDTH // 2, int(690 * SCALE)))

quit_text = font.render("Exit", True, "WHITE")
quit_rect = quit_text.get_rect(center=(WIDTH // 2, int(760 * SCALE)))

manual_text = font_trailer.render("UP/DOWN: Navigate   |   ENTER: Select   |   ESC: Quit", True, LIGHT_GRAY)
manual_rect = manual_text.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

selected_option = "Start Game"

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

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
            elif event.key == pygame.K_ESCAPE:
                pygame.quit()
                exit()

    mouse_pos = pygame.mouse.get_pos()
    if play_rect.collidepoint(mouse_pos):
        selected_option = "Start Game"
    elif score_rect.collidepoint(mouse_pos):
        selected_option = "View Highscores"
    elif instructions_rect.collidepoint(mouse_pos):
        selected_option = "Instructions"
    elif quit_rect.collidepoint(mouse_pos):
        selected_option = "Exit"

    screen.blit(background, (0, 0))
    screen.blit(play_text, play_rect)
    screen.blit(score_text, score_rect)
    screen.blit(instructions_text, instructions_rect)
    screen.blit(quit_text, quit_rect)
    screen.blit(manual_text, manual_rect)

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

