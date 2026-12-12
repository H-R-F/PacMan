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

_, failed = pygame.init()
if failed > 0:
    print(f"Warning: {failed} Pygame modules failed to initialize.")

icon = pygame.image.load(
    "/home/aelmeski/Desktop/PacMan/pacman/assets/icons/pac_man_icon.png"
)
pygame.display.set_icon(icon)
pygame.display.set_caption("PacMan")

screen = pygame.display.set_mode((960, 1051))
backround_surface = pygame.image.load("/home/aelmeski/Desktop/PacMan/pacman/assets/backgrounds/PacMan_Menu.jpeg")
test_font = pygame.font.Font("/home/aelmeski/Desktop/PacMan/pacman/assets/Orbitron/static/Orbitron-Bold.ttf", 36)
PLAY_SURFACE = test_font.render('PLAY', False, 'WHITE')
SCORE_SURFACE = test_font.render('LEADERBOARD', False, 'WHITE')
QUIT_SURFACE = test_font.render('QUIT', False, 'WHITE')


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
    screen.blit(backround_surface,(0,0))
    screen.blit(PLAY_SURFACE,(435, 500))
    screen.blit(SCORE_SURFACE,(330, 570))
    screen.blit(QUIT_SURFACE,(440, 640))


    pygame.display.update()
