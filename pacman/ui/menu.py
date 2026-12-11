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
import sys
import pygame
i = 0
pygame.init()

screen = pygame.display.set_mode((800, 400))

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()
    pygame.display.update()
