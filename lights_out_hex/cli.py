"""CLI interface for Lights Out Hex."""

import argparse
import sys
from typing import Optional

from .grid import HexGrid, HexCoord
from .game import LightsOutHex, LightsOutSolver


def render_board(game: LightsOutHex, show_indices: bool = False) -> str:
    """Render the hexagonal board as ASCII art.

    Args:
        game: The game to render.
        show_indices: If True, show cell indices instead of on/off state.

    Returns:
        ASCII representation of the board.
    """
    grid = game.grid
    side = grid.side_length
    lines = []

    # Calculate cell width
    cell_width = 3 if show_indices else 2

    # Render row by row
    for row in range(-side + 1, side):
        # Calculate indentation and number of cells in this row
        if row < 0:
            indent = side - 1 + row
            num_cells = side + row
        else:
            indent = side - 1
            num_cells = side - row

        # Build row string
        prefix = " " * (indent * cell_width // 2)
        cells = []

        for i in range(num_cells):
            # Calculate q coordinate
            if row < 0:
                q = -row - i
            else:
                q = -i

            r = row
            coord = HexCoord(q, r)

            if grid.is_valid(coord):
                idx = grid.get_index(coord)
                if show_indices:
                    cells.append(f"[{idx:2d}]")
                else:
                    state = "##" if game.state[idx] else ".."
                    cells.append(f"[{state}]")
            else:
                cells.append("[  ]")

        line = prefix + " ".join(cells)
        lines.append(line)

    return "\n".join(lines)


def render_compact(game: LightsOutHex, show_indices: bool = False) -> str:
    """Render board in a more compact hexagonal form.

    Args:
        game: The game to render.
        show_indices: If True, show cell indices.

    Returns:
        ASCII representation.
    """
    grid = game.grid
    side = grid.side_length

    # Group cells by their "ring" (distance from center)
    rings = [[] for _ in range(side)]
    center = HexCoord(0, 0)

    for coord in grid.cells:
        dist = coord.distance(center)
        rings[dist].append(coord)

    # Sort each ring
    for i, ring in enumerate(rings):
        if i == 0:
            continue
        # Sort by angle
        ring.sort(key=lambda c: (c.q, c.r))

    lines = []
    lines.append("Hexagonal Lights Out Board")
    lines.append(f"Side length: {side}, Total cells: {len(grid)}")
    lines.append("")

    # Simple representation
    for r in range(-side + 1, side):
        row_cells = []
        indent = abs(r)

        # Find all cells with this r coordinate
        for coord in grid.cells:
            if coord.r == r:
                row_cells.append(coord)

        row_cells.sort(key=lambda c: c.q, reverse=(r < 0))

        prefix = "  " * (side - 1 - abs(r) // 2)
        cell_strs = []
        for coord in row_cells:
            idx = grid.get_index(coord)
            if show_indices:
                cell_strs.append(f"{idx:3d}")
            else:
                cell_strs.append("██" if game.state[idx] else "░░")

        lines.append(prefix + " ".join(cell_strs))

    return "\n".join(lines)


def interactive_mode(game: LightsOutHex):
    """Run interactive game mode."""
    print("\n=== Hexagonal Lights Out ===")
    print(f"Side length: {game.grid.side_length}, Total cells: {len(game.grid)}")
    print("\nCommands:")
    print("  <index>  - Press cell at index")
    print("  r        - Randomize board")
    print("  s        - Solve and show solution")
    print("  a        - Auto-solve (apply solution)")
    print("  m        - Show minimum solution")
    print("  i        - Toggle index display")
    print("  reset    - Reset board to all off")
    print("  q        - Quit")
    print()

    show_indices = False

    while True:
        print("\n" + "=" * 40)
        print(render_compact(game, show_indices))
        print()

        if game.is_solved():
            print("*** SOLVED! ***")

        cmd = input("\nEnter command: ").strip().lower()

        if cmd == "q":
            print("Goodbye!")
            break

        elif cmd == "r":
            game.randomize()
            print("Board randomized.")

        elif cmd == "reset":
            game.reset()
            print("Board reset.")

        elif cmd == "i":
            show_indices = not show_indices
            print(f"Index display: {'ON' if show_indices else 'OFF'}")

        elif cmd == "s":
            solver = LightsOutSolver(game)
            solution = solver.solve()
            if solution is None:
                print("No solution exists!")
            else:
                print(f"Solution: press cells {solution}")
                print(f"Number of presses: {len(solution)}")

        elif cmd == "m":
            solver = LightsOutSolver(game)
            min_sol = solver.get_min_solution()
            if min_sol is None:
                print("No solution exists!")
            else:
                print(f"Minimum solution: press cells {min_sol}")
                print(f"Number of presses: {len(min_sol)}")

        elif cmd == "a":
            solver = LightsOutSolver(game)
            solution = solver.get_min_solution()
            if solution is None:
                print("No solution exists!")
            else:
                print(f"Auto-solving with {len(solution)} presses...")
                for idx in solution:
                    game.press(idx)
                print("Solution applied!")

        elif cmd.isdigit():
            idx = int(cmd)
            if 0 <= idx < len(game.grid):
                game.press(idx)
                print(f"Pressed cell {idx}.")
            else:
                print(f"Invalid index. Use 0-{len(game.grid) - 1}")

        else:
            print("Unknown command. Type 'q' to quit.")


def demo_mode(side_length: int = 4):
    """Run a demonstration of the solver."""
    print(f"\n=== Lights Out Hex Demo (side={side_length}) ===\n")

    game = LightsOutHex(side_length)
    game.randomize(seed=42)

    print("Initial state:")
    print(render_compact(game))
    print()

    solver = LightsOutSolver(game)
    solution = solver.get_min_solution()

    if solution is None:
        print("No solution exists for this configuration!")
        return

    print(f"Minimum solution requires {len(solution)} presses.")
    print(f"Press cells: {solution}")
    print()

    print("Applying solution...")
    for i, idx in enumerate(solution):
        game.press(idx)
        print(f"\nStep {i + 1}: Pressed cell {idx}")
        print(render_compact(game))

    print()
    if game.is_solved():
        print("✓ Puzzle solved successfully!")
    else:
        print("✗ Something went wrong!")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Hexagonal Lights Out - Simulator and Solver"
    )
    parser.add_argument(
        "-s",
        "--side",
        type=int,
        default=4,
        help="Side length of the hexagon (default: 4)",
    )
    parser.add_argument(
        "-d", "--demo", action="store_true", help="Run demonstration mode"
    )
    parser.add_argument(
        "-g",
        "--gui",
        action="store_true",
        help="Run GUI mode with pygame visualization",
    )
    parser.add_argument("--indices", action="store_true", help="Show cell indices")

    args = parser.parse_args()

    if args.gui:
        from .visualizer import run_visualizer

        run_visualizer(args.side)
    elif args.demo:
        demo_mode(args.side)
    else:
        game = LightsOutHex(args.side)
        interactive_mode(game)


if __name__ == "__main__":
    main()
