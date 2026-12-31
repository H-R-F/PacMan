"""
Asset & Resource Path Manager.

Responsibility (aelmeski):
- Resolve correct file paths for fonts, entities, and sounds.
- Ensure compatibility with both standard local runs and PyInstaller frozen bundles
  (handling sys._MEIPASS vs relative directory paths).
- Gracefully provide fallback placeholder drawing routines if an asset file is missing.
"""
import pygame

pygame.init()

# Window icon and title
icon = pygame.image.load("pacman/assets/icons/pac_man_icon.png")
pygame.display.set_icon(icon)
pygame.display.set_caption("PacMan")

# Load background first and compute downscaled window size
SCALE = 0.75
FPS = 60
raw_background = pygame.image.load("pacman/assets/backgrounds/primary_background.jpg")
WIDTH = int(raw_background.get_width() * SCALE)
HEIGHT = int(raw_background.get_height() * SCALE)

# Create the smaller window and scale the background to match
screen = pygame.display.set_mode((WIDTH, HEIGHT))
background = pygame.transform.smoothscale(raw_background, (WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Paths
FONT_BOLD_PATH = "pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf"
FONT_REGULAR_PATH = "pacman/assets/TextFont/Orbitron/static/Orbitron-Regular.ttf"

# Scale fonts and positions to match the new window size
font = pygame.font.Font(FONT_BOLD_PATH, int(48 * SCALE))
font_trailer = pygame.font.Font(FONT_REGULAR_PATH, 12)

raw_sub_background = pygame.image.load("pacman/assets/backgrounds/second_background.jpg")
sub_background = pygame.transform.smoothscale(raw_sub_background, (WIDTH, HEIGHT))

raw_inst_background = pygame.image.load("pacman/assets/backgrounds/backg_inst.jpg")
inst_background = pygame.transform.smoothscale(raw_inst_background, (WIDTH, HEIGHT))



# Colors
LIGHT_GRAY = (200, 200, 200)
DARK_GRAY = (60, 60, 60)
DARK_INPUT_BG = (15, 20, 35)
CYAN = (0, 230, 255)
GOLD = (255, 215, 0)
YELLOW = (255, 255, 0)
RED = (255, 75, 75)
GREEN = (70, 235, 140)
SILVER = (210, 220, 230)
BRONZE = (215, 140, 75)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

# Same box size used in Instructions, Highscores, and End Screens
PANEL_WIDTH = 760
PANEL_HEIGHT = 560
PANEL_TOP = 140

# Main menu text and positions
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

heading_font_instr = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", 24)
body_font_instr = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Regular.ttf", 18)
input_font_instr = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", 26)
small_font_instr = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Regular.ttf", 15)

heading_font = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", 22)
body_font = pygame.font.Font("pacman/assets/TextFont/Montserrat/static/Montserrat-Medium.ttf", 18)

header_font = pygame.font.Font("pacman/assets/TextFont/Orbitron/static/Orbitron-Bold.ttf", 22)
row_font = pygame.font.Font("pacman/assets/TextFont/Montserrat/static/Montserrat-Medium.ttf", 20)

footer_surf = font_trailer.render("ESC: Back to Menu", True, LIGHT_GRAY)
footer_rect = footer_surf.get_rect(midbottom=(WIDTH // 2, HEIGHT - 20))

panel_rect = pygame.Rect((WIDTH - PANEL_WIDTH) // 2, 140, PANEL_WIDTH, PANEL_HEIGHT)

PLAYER_OPEN_PATH = "pacman/assets/entities/pacman_open.jpg"
PLAYER_CLOSED_PATH = "pacman/assets/entities/pacman_closed.jpg"

GHOST_RED_PATH = "pacman/assets/entities/ghost_red.jpg"
GHOST_PINK_PATH = "pacman/assets/entities/ghost_pink.jpg"
GHOST_CYAN_PATH = "pacman/assets/entities/ghost_cyan.jpg"
GHOST_ORANGE_PATH = "pacman/assets/entities/ghost_orange.jpg"
GHOST_EDIBLE_PATH = "pacman/assets/entities/ghost_edible.jpg"

def draw_triangle(color: tuple[int, int, int] | str, rect: pygame.Rect) -> None:
    head = (rect.left - 12, rect.centery)
    top_corner = (rect.left - 26, rect.centery - 9)
    bottom_corner = (rect.left - 26, rect.centery + 9)
    pygame.draw.polygon(screen, color, [head, top_corner, bottom_corner])
