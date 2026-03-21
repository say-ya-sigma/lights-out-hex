"""Find optimal solutions for top row patterns."""

from lights_out_hex.grid import HexCoord
from lights_out_hex.game import LightsOutHex, LightsOutSolver

# Top row patterns (col 0 to 6)
PATTERNS = {
    (0, 0, 1, 0, 1, 0, 0): "Center Single",
    (1, 1, 0, 0, 0, 1, 1): "Both Ends Pair",
    (1, 1, 1, 0, 1, 1, 1): "All Except Center Gap",
    (0, 1, 0, 1, 0, 1, 0): "Alternating",
    (1, 0, 0, 1, 0, 0, 1): "Wings",
    (0, 1, 1, 1, 1, 1, 0): "Center Block",
    (1, 0, 1, 1, 1, 0, 1): "Double Wings",
}


def find_solution_for_pattern(pattern):
    """Find optimal solution for a top row pattern using solver."""
    game = LightsOutHex(4)
    game.reset()

    # Set up the pattern in top row
    for col, is_lit in enumerate(pattern):
        if is_lit:
            coord = HexCoord(col, 0)
            idx = game.grid.get_index(coord)
            game.state[idx] = True

    # Use solver to find minimum solution
    solver = LightsOutSolver(game)
    solution = solver.get_min_solution()
    return solution


def main():
    print("Finding optimal solutions for top row patterns...\n")

    solutions = {}
    for pattern, name in PATTERNS.items():
        solution = find_solution_for_pattern(pattern)
        solutions[pattern] = solution

        if solution:
            # Convert indices to coordinates
            game = LightsOutHex(4)
            coords = [game.grid.get_coord(idx) for idx in solution]
            print(f"{name}")
            print(f"  Pattern: {pattern}")
            print(f"  Solution ({len(solution)} presses):")
            for coord in sorted(coords, key=lambda c: (c.row, c.col)):
                print(f"    ({coord.col},{coord.row})")
            print()
        else:
            print(f"{name}: No solution found!\n")

    # Output as Python dict for hardcoding
    print("\n" + "=" * 60)
    print("HARDCODED SOLUTIONS:")
    print("=" * 60)
    print("TOP_PATTERN_SOLUTIONS = {")
    for pattern, solution in solutions.items():
        if solution:
            print(f"    {pattern}: {solution},  # {PATTERNS[pattern]}")
    print("}")


if __name__ == "__main__":
    main()
