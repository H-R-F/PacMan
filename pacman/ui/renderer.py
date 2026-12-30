"""
Graphical Renderer & HUD Display.

Responsibility (aelmeski):
- Initialize game window and graphical canvas (using Pygame or simple graphical library).
- Render maze walls, corridors, regular pacgums, and super-pacgums.
- Draw Pac-Man and ghost entities with appropriate colors and animations.
- Render persistent In-Game HUD during gameplay:
  * Current score
  * Remaining lives (counter and icons)
  * Current level number
  * Remaining level countdown timer
"""

"""
Gameplay renderer for Pac-Man.
Draws the maze bitmask walls, pellets, animated entities, HUD,
and the brief Level Completed overlay from Game.get_state().
"""

from typing import Any

import pygame

from pacman.maze.grid import DOWN, LEFT, RIGHT, UP
from pacman.ui.assets import *


class GameRenderer:
    """Render a Game.get_state() snapshot onto the display surface."""

    def __init__(self, screen: pygame.Surface, clock: pygame.time.Clock) -> None:
        """Load raw sprite images and initialize animation state."""
        self.screen: pygame.Surface = screen
        self.clock: pygame.time.Clock = clock

        # Load base images once (assets.py keeps only the path strings)
        self.player_open_raw: pygame.Surface = pygame.image.load(PLAYER_OPEN_PATH).convert_alpha()
        self.player_closed_raw: pygame.Surface = pygame.image.load(PLAYER_CLOSED_PATH).convert_alpha()

        self.ghost_red_raw: pygame.Surface = pygame.image.load(GHOST_RED_PATH).convert_alpha()
        self.ghost_pink_raw: pygame.Surface = pygame.image.load(GHOST_PINK_PATH).convert_alpha()
        self.ghost_cyan_raw: pygame.Surface = pygame.image.load(GHOST_CYAN_PATH).convert_alpha()
        self.ghost_orange_raw: pygame.Surface = pygame.image.load(GHOST_ORANGE_PATH).convert_alpha()
        self.ghost_edible_raw: pygame.Surface = pygame.image.load(GHOST_EDIBLE_PATH).convert_alpha()

        # Scaled versions get built automatically for each level's tile size
        self.current_tile_size: int = 0
        self.player_open: pygame.Surface = self.player_open_raw
        self.player_closed: pygame.Surface = self.player_closed_raw
        self.ghost_red: pygame.Surface = self.ghost_red_raw
        self.ghost_pink: pygame.Surface = self.ghost_pink_raw
        self.ghost_cyan: pygame.Surface = self.ghost_cyan_raw
        self.ghost_orange: pygame.Surface = self.ghost_orange_raw
        self.ghost_edible: pygame.Surface = self.ghost_edible_raw

        # Simple frame counter (0..19 at 60 FPS -> swaps every ~0.16s)
        self.anim_timer: int = 0
        self.hud_height: int = 75
        self.padding: int = 24

    def prepare_entities(self, tile_size: int) -> None:
        """Scale entities once to fit inside a maze tile."""
        self.current_tile_size = tile_size
        sprite_size = max(8, tile_size - 4)
        size = (sprite_size, sprite_size)

        self.player_open = pygame.transform.smoothscale(self.player_open_raw, size)
        self.player_closed = pygame.transform.smoothscale(self.player_closed_raw, size)
        self.ghost_red = pygame.transform.smoothscale(self.ghost_red_raw, size)
        self.ghost_pink = pygame.transform.smoothscale(self.ghost_pink_raw, size)
        self.ghost_cyan = pygame.transform.smoothscale(self.ghost_cyan_raw, size)
        self.ghost_orange = pygame.transform.smoothscale(self.ghost_orange_raw, size)
        self.ghost_edible = pygame.transform.smoothscale(self.ghost_edible_raw, size)

    def get_layout(self, maze: list[list[int]]) -> tuple[int, int, int]:
        """Calculate tile_size and top-left pixel offset to center the maze."""
        maze_height = len(maze)
        maze_width = len(maze[0])

        avail_w = WIDTH - (self.padding * 2)
        avail_h = HEIGHT - self.hud_height - self.padding

        tile_size = min(avail_w // maze_width, avail_h // maze_height)
        offset_x = (WIDTH - (maze_width * tile_size)) // 2
        offset_y = self.hud_height + ((avail_h - (maze_height * tile_size)) // 2)
        return tile_size, offset_x, offset_y

    def draw_hud(self, state: dict[str, Any]) -> None:
        """Draw score, level, remaining time, and lives across the top bar."""
        score_surf = heading_font.render("SCORE: " + str(state["score"]), True, "WHITE")
        level_surf = heading_font.render("LEVEL: " + str(state["level"]), True, CYAN)
        time_surf = heading_font.render("TIME: " + str(state["remaining_time"]), True, "YELLOW")
        lives_surf = heading_font.render("LIVES: " + str(state["player"]["lives"]), True, "WHITE")

        y = self.hud_height // 2
        self.screen.blit(score_surf, score_surf.get_rect(midleft=(40, y)))
        self.screen.blit(level_surf, level_surf.get_rect(center=(WIDTH // 2 - 110, y)))
        self.screen.blit(time_surf, time_surf.get_rect(center=(WIDTH // 2 + 110, y)))
        self.screen.blit(lives_surf, lives_surf.get_rect(midright=(WIDTH - 40, y)))

    def draw_maze(self, maze: list[list[int]], tile_size: int, offset_x: int, offset_y: int) -> None:
        """Draw solid walls (15) and bitmask wall edges."""
        for y in range(len(maze)):
            for x in range(len(maze[y])):
                cell = maze[y][x]
                px = offset_x + (x * tile_size)
                py = offset_y + (y * tile_size)

                if cell == 15:
                    pygame.draw.rect(self.screen, CYAN, (px, py, tile_size, tile_size))
                else:
                    if cell & UP:
                        pygame.draw.line(self.screen, CYAN, (px, py), (px + tile_size, py), 2)
                    if cell & RIGHT:
                        pygame.draw.line(self.screen, CYAN, (px + tile_size, py), (px + tile_size, py + tile_size), 2)
                    if cell & DOWN:
                        pygame.draw.line(self.screen, CYAN, (px, py + tile_size), (px + tile_size, py + tile_size), 2)
                    if cell & LEFT:
                        pygame.draw.line(self.screen, CYAN, (px, py), (px, py + tile_size), 2)

    def draw_pellets(self, pellets: list[dict[str, Any]], tile_size: int, offset_x: int, offset_y: int) -> None:
        """Draw uncollected Pac-Dots and blinking Power Pellets."""
        dot_radius = max(2, tile_size // 8)
        super_radius = max(5, tile_size // 3)

        for pellet in pellets:
            if pellet["collected"]:
                continue

            x, y = pellet["position"]
            center_x = offset_x + (x * tile_size) + (tile_size // 2)
            center_y = offset_y + (y * tile_size) + (tile_size // 2)

            if pellet["is_super"]:
                pygame.draw.circle(self.screen, "YELLOW", (center_x, center_y), super_radius)
            else:
                pygame.draw.circle(self.screen, "WHITE", (center_x, center_y), dot_radius)

    def draw_player(self, player: dict[str, Any], tile_size: int, offset_x: int, offset_y: int) -> None:
        """Draw Pac-Man alternating between open and closed mouth entities."""
        x, y = player["position"]
        direction = player["direction"]

        if self.anim_timer < 10:
            base_img = self.player_open
        else:
            base_img = self.player_closed

        # direction == 0 (idle at spawn) stays facing right
        if direction == UP:
            img = pygame.transform.rotate(base_img, 90)
        elif direction == DOWN:
            img = pygame.transform.rotate(base_img, -90)
        elif direction == LEFT:
            img = pygame.transform.flip(base_img, True, False)
        else:
            img = base_img

        center_x = offset_x + (x * tile_size) + (tile_size // 2)
        center_y = offset_y + (y * tile_size) + (tile_size // 2)
        rect = img.get_rect(center=(center_x, center_y))
        self.screen.blit(img, rect)

    def draw_ghosts( self, ghosts: list[dict[str, Any]], tile_size: int, offset_x: int, offset_y: int) -> None:
        """Draw each ghost with a 2px vertical wiggle for foot animation."""
        if self.anim_timer < 10:
            offset_anim_y = 0
        else:
            offset_anim_y = 2

        for ghost in ghosts:
            x, y = ghost["position"]
            center_x = offset_x + (x * tile_size) + (tile_size // 2)
            center_y = offset_y + (y * tile_size) + (tile_size // 2)

            if ghost["is_eaten"]:
                # Small white eyes while waiting for respawn
                pygame.draw.circle(self.screen, "WHITE", (center_x - 4, center_y), 3)
                pygame.draw.circle(self.screen, "WHITE", (center_x + 4, center_y), 3)
                continue

            if ghost["is_edible"]:
                img = self.ghost_edible
            elif ghost["id"] == "top_left":
                img = self.ghost_red
            elif ghost["id"] == "top_right":
                img = self.ghost_pink
            elif ghost["id"] == "bottom_left":
                img = self.ghost_cyan
            else:
                img = self.ghost_orange

            rect = img.get_rect(center=(center_x, center_y + offset_anim_y))
            self.screen.blit(img, rect)

    def draw(self, state: dict[str, Any]) -> None:
        """Advance animation timer (unless paused) and render one frame."""
        if not state["paused"]:
            self.anim_timer = self.anim_timer + 1
            if self.anim_timer >= 20:
                self.anim_timer = 0

        maze = state["maze"]
        tile_size, offset_x, offset_y = self.get_layout(maze)

        if tile_size != self.current_tile_size:
            self.prepare_entities(tile_size)

        self.screen.fill("BLACK")
        self.draw_hud(state)
        self.draw_maze(maze, tile_size, offset_x, offset_y)
        self.draw_pellets(state["pellets"], tile_size, offset_x, offset_y)
        self.draw_ghosts(state["ghosts"], tile_size, offset_x, offset_y)
        self.draw_player(state["player"], tile_size, offset_x, offset_y)

    def show_level_completed(self, level_number: int) -> str:
        """Show a 2-second Level Completed overlay without blocking QUIT."""
        frozen_frame = self.screen.copy()

        veil = pygame.Surface((WIDTH, HEIGHT))
        veil.fill("BLACK")
        veil.set_alpha(160)

        panel_rect = pygame.Rect((WIDTH - 540) // 2, (HEIGHT - 220) // 2, 540, 220)
        panel_bg = pygame.Surface(panel_rect.size)
        panel_bg.fill("BLACK")
        panel_bg.set_alpha(220)

        title_surf = font.render("LEVEL " + str(level_number) + " COMPLETED!", True, "YELLOW")
        title_rect = title_surf.get_rect(center=(WIDTH // 2, panel_rect.centery - 15))

        hint_surf = font_trailer.render("Get ready for the next level...", True, LIGHT_GRAY)
        hint_rect = hint_surf.get_rect(center=(WIDTH // 2, panel_rect.centery + 45))

        timer = 0
        while timer < 120:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "Exit"

            self.screen.blit(frozen_frame, (0, 0))
            self.screen.blit(veil, (0, 0))
            self.screen.blit(panel_bg, panel_rect.topleft)
            pygame.draw.rect(self.screen, CYAN, panel_rect, width=2)
            self.screen.blit(title_surf, title_rect)
            self.screen.blit(hint_surf, hint_rect)

            pygame.display.update()
            self.clock.tick(60)
            timer = timer + 1

        return "Continue"
