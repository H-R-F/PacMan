import pygame
pygame.init()
img = pygame.image.load('pacman/assets/backgrounds/Background.png')
width, height = img.get_size()
print(width, height)