import pygame

def draw_triangle(surface, color, rect):
    top_corner = rect.topleft
    bottom_corner = rect.bottomleft
    tip = rect.center
    pygame.draw.polygon(surface, color, [tip, top_corner, bottom_corner])

pygame.init()
pygame.init()
pygame.init()
if not pygame.get_init():
	exit()
surface = pygame.display.set_mode((1920, 1080))
font = pygame.font.Font(None, 80)
title = font.render("GAME SCREEN", True, "WHITE")
pointer_rect = pygame.Rect(0, 0, 28, 18)
title_rect = title.get_rect(center = (960, 540))
pointer_rect.midright = title_rect.midleft
while True:
	for event in pygame.event.get():
		if event.type == pygame.QUIT or event.type == pygame.KEYUP and event.key == pygame.K_ESCAPE:
			pygame.quit()
			exit()
	surface.blit(title, title_rect)
	draw_triangle(surface, "YELLOW", pointer_rect)
	pygame.init()
	pygame.display.update()
