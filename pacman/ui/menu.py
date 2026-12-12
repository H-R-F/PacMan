"""
Main Menu & In-Game Pause Menu.

Responsibility:
- Render Main Menu interface:
  * Start Game (launch campaign)
  * View Highscores (display Top 10 scores with player names)
  * Instructions (display keyboard controls and game rules)
  * Exit (cleanly close application)
- Render Pause Menu interface:
  * Resume the ongoing game
  * Return to Main Menu

Assigned Developer:
- P2
"""

import pygame

pygame.init()

icon = pygame.image.load(
    "/home/ayoub/PacMan/pacman/assets/icons/pac_man_icon.png"
)
pygame.display.set_icon(icon)
pygame.display.set_caption("PacMan")

screen = pygame.display.set_mode((420, 500))
backround_surface = pygame.image.load("/home/ayoub/PacMan/pacman/assets/backgrounds/PacMan Menu.png")


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
    screen.blit(backround_surface,(0,0))
    pygame.display.update()
