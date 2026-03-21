"""Pygame-based visualization for Lights Out Hex."""

import math
import sys
from typing import List, Optional, Tuple

import pygame

from .grid import HexCoord, HexGrid
from .game import LightsOutHex, LightsOutSolver


# Colors
COLOR_BG = (30, 30, 40)
COLOR_HEX_OFF = (50, 50, 70)
COLOR_HEX_ON = (255, 220, 100)
COLOR_HEX_HOVER = (80, 80, 100)
COLOR_HEX_BORDER = (100, 100, 130)
COLOR_TEXT = (255, 255, 255)
COLOR_TEXT_DIM = (150, 150, 170)
COLOR_BUTTON = (70, 130, 200)
COLOR_BUTTON_HOVER = (90, 160, 230)
COLOR_SOLVED = (100, 200, 100)
COLOR_CHASING = (100, 150, 255)  # Blue for chasing steps
COLOR_HARDCODED = (255, 100, 100)  # Red for hardcoded steps


class Button:
    """Simple button for pygame UI."""

    def __init__(
        self,
        x: int,
        y: int,
        width: int,
        height: int,
        text: str,
        callback=None,
        font_size: int = 20,
    ):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.font_size = font_size
        self.hovered = False

    def draw(self, screen: pygame.Surface, font: pygame.font.Font):
        color = COLOR_BUTTON_HOVER if self.hovered else COLOR_BUTTON
        pygame.draw.rect(screen, color, self.rect, border_radius=5)
        pygame.draw.rect(screen, COLOR_TEXT_DIM, self.rect, 2, border_radius=5)

        text_surface = font.render(self.text, True, COLOR_TEXT)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEMOTION:
            self.hovered = self.rect.collidepoint(event.pos)

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.rect.collidepoint(event.pos) and self.callback:
                self.callback()
                return True

        return False


class Cell:
    """Represents a circular cell in the game."""

    def __init__(
        self, coord: HexCoord, center: Tuple[float, float], radius: float, index: int
    ):
        self.coord = coord
        self.center = center
        self.radius = radius
        self.index = index
        self.hovered = False

    def draw(
        self,
        screen: pygame.Surface,
        is_on: bool,
        font: pygame.font.Font,
        show_indices: bool = False,
        show_solution: bool = False,
        solution_color: Optional[Tuple[int, int, int]] = None,
    ):
        """Draw the circle on screen."""
        if is_on:
            color = COLOR_HEX_ON
            # Draw glow effect
            glow_radius = int(self.radius * 1.5)
            for r in range(glow_radius, int(self.radius), -4):
                alpha = int(60 * (1 - (r - self.radius) / (glow_radius - self.radius)))
                glow_surface = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
                pygame.draw.circle(glow_surface, (255, 220, 100, alpha), (r, r), r)
                screen.blit(
                    glow_surface, (int(self.center[0] - r), int(self.center[1] - r))
                )
        elif self.hovered:
            color = COLOR_HEX_HOVER
        else:
            color = COLOR_HEX_OFF

        # Draw main circle
        pygame.draw.circle(
            screen, color, (int(self.center[0]), int(self.center[1])), int(self.radius)
        )
        pygame.draw.circle(
            screen,
            COLOR_HEX_BORDER,
            (int(self.center[0]), int(self.center[1])),
            int(self.radius),
            2,
        )

        # Draw solution indicator
        if show_solution:
            inner_radius = self.radius * 0.4
            indicator_color = solution_color if solution_color else (255, 100, 100)
            pygame.draw.circle(
                screen,
                indicator_color,
                (int(self.center[0]), int(self.center[1])),
                int(inner_radius),
            )

        # Draw index
        if show_indices:
            text = font.render(str(self.index), True, COLOR_TEXT)
            text_rect = text.get_rect(center=self.center)
            screen.blit(text, text_rect)

    def contains_point(self, pos: Tuple[int, int]) -> bool:
        """Check if point is inside the circle."""
        dx = pos[0] - self.center[0]
        dy = pos[1] - self.center[1]
        return (dx * dx + dy * dy) <= (self.radius * self.radius)


class LightsOutVisualizer:
    """Pygame-based visualizer for Lights Out Hex."""

    # Top row pattern names
    TOP_PATTERNS = {
        (0, 0, 1, 0, 1, 0, 0): "Center Single",
        (1, 1, 0, 0, 0, 1, 1): "Both Ends Pair",
        (1, 1, 1, 0, 1, 1, 1): "All Except Center Gap",
        (0, 1, 0, 1, 0, 1, 0): "Alternating",
        (1, 0, 0, 1, 0, 0, 1): "Wings",
        (0, 1, 1, 1, 1, 1, 0): "Center Block",
        (1, 0, 1, 1, 1, 0, 1): "Double Wings",
        (0, 0, 0, 0, 0, 0, 0): "Clear",
    }

    # Hardcoded optimal solutions for each top row pattern
    # Solutions are sorted top-to-bottom (row 0 first) for execution order
    TOP_PATTERN_SOLUTIONS = {
        (0, 0, 1, 0, 1, 0, 0): [
            2,
            6,
            8,
            11,
            12,
            14,
            15,
            17,
            19,
            22,
            23,
            24,
            25,
            26,
            27,
        ],
        (1, 1, 0, 0, 0, 1, 1): [
            0,
            2,
            7,
            11,
            12,
            13,
            15,
            16,
            20,
            26,
            27,
            29,
            30,
            32,
            36,
        ],
        (1, 1, 1, 0, 1, 1, 1): [2, 5, 7, 11, 14, 15, 21, 22, 24, 28, 29, 31, 32, 34],
        (0, 1, 0, 1, 0, 1, 0): [
            2,
            4,
            5,
            7,
            9,
            12,
            13,
            17,
            18,
            20,
            25,
            26,
            27,
            29,
            31,
            32,
            34,
        ],
        (1, 0, 0, 1, 0, 0, 1): [2, 4, 6, 8, 9, 13, 18, 19, 20, 21, 23, 28],
        (0, 1, 1, 1, 1, 1, 0): [
            1,
            2,
            3,
            5,
            6,
            11,
            12,
            14,
            16,
            17,
            18,
            21,
            31,
            32,
            33,
            34,
        ],
        (1, 0, 1, 1, 1, 0, 1): [
            4,
            9,
            11,
            12,
            13,
            14,
            15,
            17,
            18,
            20,
            21,
            22,
            24,
            25,
            26,
            27,
            28,
        ],
    }

    def __init__(self, game: LightsOutHex, cell_radius: int = 25):
        self.game = game
        self.grid = game.grid
        self.cell_radius = cell_radius
        self.cells: List[Cell] = []
        self.solution: Optional[List[int]] = None
        self.show_solution = False
        self.show_indices = False
        self.animation_steps: List[int] = []
        self.animation_index = 0
        self.animation_delay = 300  # ms
        self.last_animation_time = 0
        self.is_animating = False
        self.top_pattern_name: Optional[str] = None
        self.chasing_steps_count: int = (
            0  # Number of chasing steps before hardcoded solution
        )

        # Initialize pygame
        pygame.init()

        # Calculate window size
        self._calculate_layout()

        self.screen = pygame.display.set_mode((self.width, self.height))
        pygame.display.set_caption("Lights Out Hex")

        # Fonts
        self.font_large = pygame.font.Font(None, 36)
        self.font_medium = pygame.font.Font(None, 28)
        self.font_small = pygame.font.Font(None, 22)

        # Create cells
        self._create_cells()

        # Create buttons
        self._create_buttons()

    def _calculate_layout(self):
        """Calculate window dimensions."""
        side = self.grid.side_length

        # Hex grid dimensions using proper hexagon geometry
        hex_height = math.sqrt(3) * self.cell_radius
        h_spacing = self.cell_radius * 1.5
        v_spacing = hex_height

        # For [4,5,6,7,6,5,4] pattern
        num_cols = 2 * side - 1
        max_col_length = 2 * side - 1  # Middle column is longest

        # Calculate grid bounds
        max_width = num_cols * h_spacing + self.cell_radius * 2
        max_height = max_col_length * v_spacing + v_spacing  # Extra for offset

        # Add space for UI
        self.grid_offset_x = 120
        self.grid_offset_y = 260
        self.width = int(max_width * 1.3) + self.grid_offset_x * 2
        self.height = int(max_height * 1.3) + self.grid_offset_y + 220

    def _create_cells(self):
        """Create cell objects for each cell using vertical column layout."""
        side = self.grid.side_length

        # Spacing between cells - use proper hexagon geometry with extra space
        hex_height = math.sqrt(3) * self.cell_radius
        h_spacing = self.cell_radius * 1.5 * 1.3  # 3/4 of hex width + 30% extra
        v_spacing = hex_height * 1.3  # Full hex height + 30% extra

        # Calculate grid center offset
        num_cols = 2 * side - 1
        grid_width = num_cols * h_spacing
        start_x = (self.width - grid_width) // 2 + h_spacing // 2
        start_y = self.grid_offset_y + 80

        # Calculate center column index
        num_cols = 2 * side - 1
        center_col = (num_cols - 1) // 2  # For side=4: 7 cols, center is 3

        for i, coord in enumerate(self.grid.cells):
            x = start_x + coord.col * h_spacing

            # Offset: distance from center column * 0.5
            # Center column (col 3) at top (no offset, smallest y)
            # col 2,4: 0.5 down, col 1,5: 1.0 down, col 0,6: 1.5 down
            dist_from_center = abs(coord.col - center_col)
            col_offset = dist_from_center * 0.5 * v_spacing

            # Add offset (larger y = move down on screen)
            y = start_y + coord.row * v_spacing + col_offset

            cell = Cell(coord, (x, y), self.cell_radius, i)
            self.cells.append(cell)

    def _create_buttons(self):
        """Create UI buttons."""
        button_y = self.height - 140
        button_width = 100
        button_height = 35
        spacing = 10

        start_x = (self.width - (button_width * 5 + spacing * 4)) // 2

        self.buttons = [
            Button(
                start_x,
                button_y,
                button_width,
                button_height,
                "Random",
                self._randomize,
            ),
            Button(
                start_x + (button_width + spacing),
                button_y,
                button_width,
                button_height,
                "Reset",
                self._reset,
            ),
            Button(
                start_x + (button_width + spacing) * 2,
                button_y,
                button_width,
                button_height,
                "Solve",
                self._solve,
            ),
            Button(
                start_x + (button_width + spacing) * 3,
                button_y,
                button_width,
                button_height,
                "Indices",
                self._toggle_indices,
            ),
            Button(
                start_x + (button_width + spacing) * 4,
                button_y,
                button_width,
                button_height,
                "Quit",
                self._quit,
            ),
        ]

    def _randomize(self):
        # Reset to all off first
        self.game.reset()
        # Randomly press cells to create a solvable pattern
        import random

        num_presses = random.randint(self.game.size // 3, self.game.size)
        pressed = set()
        for _ in range(num_presses):
            idx = random.randint(0, self.game.size - 1)
            if idx not in pressed:
                self.game.press(idx)
                pressed.add(idx)
        self.solution = None
        self.show_solution = False
        self.is_animating = False

    def _reset(self):
        self.game.reset()
        self.solution = None
        self.show_solution = False
        self.is_animating = False

    def _solve(self):
        """Chase lights from bottom to top.

        Repeatedly find the lowest lit cell and press the cell above it.
        Leaves only the top row pattern.
        """
        from .grid import HexCoord

        steps = []
        test_game = self.game.copy()

        while True:
            # Find the lowest (largest row) lit cell
            lowest_lit = None
            lowest_row = -1

            for col in range(len(self.game.grid._col_lengths)):
                col_length = self.game.grid.get_col_length(col)
                for row in range(col_length - 1, 0, -1):  # From bottom to row 1
                    coord = HexCoord(col, row)
                    idx = self.game.grid.get_index(coord)
                    if test_game.state[idx] and row > lowest_row:
                        lowest_lit = coord
                        lowest_row = row
                        break  # Found in this column, move to next

            # If no lit cell found below top row, we're done
            if lowest_lit is None:
                break

            # Press the cell directly above the lowest lit cell
            above_coord = HexCoord(lowest_lit.col, lowest_lit.row - 1)
            above_idx = self.game.grid.get_index(above_coord)
            steps.append(above_idx)
            test_game.press(above_idx)

        # Detect top row pattern after chasing
        top_cells = self.game.grid.get_top_cells()
        top_pattern = tuple(
            int(test_game.state[self.game.grid.get_index(c)]) for c in top_cells
        )
        self.top_pattern_name = self.TOP_PATTERNS.get(top_pattern, "Unknown")

        # Record number of chasing steps before adding hardcoded solution
        self.chasing_steps_count = len(steps)

        # If pattern has a hardcoded solution, use it
        if top_pattern in self.TOP_PATTERN_SOLUTIONS:
            # Add hardcoded solution steps to complete the solve
            # Sort by row (top-to-bottom, row 0 first)
            hardcoded_steps = sorted(
                self.TOP_PATTERN_SOLUTIONS[top_pattern],
                key=lambda idx: self.game.grid.get_coord(idx).row,
            )
            steps.extend(hardcoded_steps)
            # Apply to test game to verify
            for idx in hardcoded_steps:
                test_game.press(idx)

        self.solution = steps if steps else []
        self.show_solution = False

        # Start animation immediately with 0.5s delay
        if self.solution:
            self.animation_steps = self.solution.copy()
            self.animation_index = 0
            self.is_animating = True
            self.animation_delay = 500
            self.last_animation_time = pygame.time.get_ticks()

    def _auto_solve(self):
        if self.solution is None:
            self._solve()

        if self.solution:
            self.animation_steps = self.solution.copy()
            self.animation_index = 0
            self.is_animating = True
            self.last_animation_time = pygame.time.get_ticks()
            self.show_solution = False

    def _toggle_indices(self):
        self.show_indices = not self.show_indices

    def _quit(self):
        self.running = False

    def run(self):
        """Main game loop."""
        self.running = True
        clock = pygame.time.Clock()

        while self.running:
            current_time = pygame.time.get_ticks()

            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False

                # Handle button events
                for button in self.buttons:
                    button.handle_event(event)

                # Handle cell clicks
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    if not self.is_animating:
                        for cell in self.cells:
                            if cell.hovered:
                                self.game.press(cell.index)
                                self.solution = None
                                self.show_solution = False
                                break

            # Handle animation
            if self.is_animating and self.animation_index < len(self.animation_steps):
                if current_time - self.last_animation_time >= self.animation_delay:
                    idx = self.animation_steps[self.animation_index]
                    self.game.press(idx)
                    self.animation_index += 1
                    self.last_animation_time = current_time

                    if self.animation_index >= len(self.animation_steps):
                        self.is_animating = False

            # Update hover states
            mouse_pos = pygame.mouse.get_pos()
            for cell in self.cells:
                cell.hovered = cell.contains_point(mouse_pos)

            # Draw
            self._draw()

            clock.tick(60)

        pygame.quit()

    def _draw(self):
        """Render the game state."""
        self.screen.fill(COLOR_BG)

        # Draw title
        title = self.font_large.render("Lights Out Hex", True, COLOR_TEXT)
        title_rect = title.get_rect(center=(self.width // 2, 30))
        self.screen.blit(title, title_rect)

        # Draw stats
        side_text = self.font_small.render(
            f"Side: {self.grid.side_length}", True, COLOR_TEXT_DIM
        )
        self.screen.blit(side_text, (20, 60))

        cells_on = sum(self.game.state)
        cells_text = self.font_small.render(
            f"Lights on: {cells_on}", True, COLOR_TEXT_DIM
        )
        self.screen.blit(cells_text, (20, 85))

        # Draw solved indicator
        if self.game.is_solved():
            solved_text = self.font_medium.render("SOLVED!", True, COLOR_SOLVED)
            solved_rect = solved_text.get_rect(center=(self.width // 2, 60))
            self.screen.blit(solved_text, solved_rect)

        # Draw solution info
        if self.solution and not self.is_animating:
            sol_text = self.font_small.render(
                f"Solution: {len(self.solution)} presses", True, COLOR_TEXT_DIM
            )
            self.screen.blit(sol_text, (self.width - 200, 60))

        # Draw top row pattern name
        if self.top_pattern_name:
            pattern_text = self.font_medium.render(
                f"Pattern: {self.top_pattern_name}", True, COLOR_SOLVED
            )
            pattern_rect = pattern_text.get_rect(center=(self.width // 2, 85))
            self.screen.blit(pattern_text, pattern_rect)

        # Draw cells
        for cell in self.cells:
            is_solution_cell = (
                self.solution is not None
                and cell.index in self.solution
                and self.show_solution
            )
            cell.draw(
                self.screen,
                self.game.state[cell.index],
                self.font_small,
                self.show_indices,
                is_solution_cell,
            )

        # Draw buttons
        for button in self.buttons:
            button.draw(self.screen, self.font_medium)

        # Draw step indicators during animation
        if self.is_animating and self.solution:
            # Split solution into chasing steps and hardcoded steps
            chasing_end = self.chasing_steps_count

            # Collect remaining indices for each phase
            remaining_chasing = set()
            remaining_hardcoded = set()

            for i in range(self.animation_index, min(chasing_end, len(self.solution))):
                remaining_chasing.add(self.solution[i])

            for i in range(max(self.animation_index, chasing_end), len(self.solution)):
                remaining_hardcoded.add(self.solution[i])

            # Draw markers
            for cell in self.cells:
                in_chasing = cell.index in remaining_chasing
                in_hardcoded = cell.index in remaining_hardcoded

                if in_chasing and in_hardcoded:
                    # Both phases - draw purple
                    color = (150, 100, 200)  # Purple
                elif in_chasing:
                    # Only chasing - draw blue
                    color = COLOR_CHASING
                elif in_hardcoded:
                    # Only hardcoded - draw red
                    color = COLOR_HARDCODED
                else:
                    continue

                pygame.draw.circle(
                    self.screen,
                    color,
                    (int(cell.center[0]), int(cell.center[1])),
                    int(cell.radius + 6),
                    2,
                )

        # Draw instructions
        instructions = ["Click cells to toggle", "R = Randomize, Esc = Quit"]
        for i, instruction in enumerate(instructions):
            text = self.font_small.render(instruction, True, COLOR_TEXT_DIM)
            self.screen.blit(text, (20, self.height - 50 + i * 20))

        pygame.display.flip()


def run_visualizer(side_length: int = 4):
    """Run the pygame visualizer."""
    game = LightsOutHex(side_length)
    visualizer = LightsOutVisualizer(game)
    visualizer.run()


if __name__ == "__main__":
    run_visualizer()
