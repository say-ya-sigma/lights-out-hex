"""Verification script for Lights Out Hex puzzle generation and solving."""

import random
from lights_out_hex.grid import HexGrid, HexCoord
from lights_out_hex.game import LightsOutHex, LightsOutSolver


def test_random_puzzle_solvable(num_tests=100, side_length=4):
    """Test that randomly generated puzzles are solvable."""
    print(f"Testing {num_tests} random puzzles (side={side_length})...")

    unsolvable_count = 0

    for i in range(num_tests):
        # Create fresh game
        game = LightsOutHex(side_length)
        game.reset()

        # Randomize by pressing random cells (guaranteed solvable)
        num_presses = random.randint(game.size // 3, game.size)
        pressed = set()
        for _ in range(num_presses):
            idx = random.randint(0, game.size - 1)
            if idx not in pressed:
                game.press(idx)
                pressed.add(idx)

        # Try to solve
        solver = LightsOutSolver(game)
        solution = solver.get_min_solution()

        if solution is None:
            unsolvable_count += 1
            print(f"  Test {i + 1}: UNSOLVABLE! Pressed {len(pressed)} cells")
        else:
            # Verify solution works
            test_game = game.copy()
            for idx in solution:
                test_game.press(idx)

            if not test_game.is_solved():
                print(f"  Test {i + 1}: Solution doesn't work!")
            else:
                print(f"  Test {i + 1}: OK (solution: {len(solution)} presses)")

    print(f"\nResults: {unsolvable_count}/{num_tests} unsolvable puzzles")
    return unsolvable_count == 0


def test_chasing_lights_algorithm(num_tests=50, side_length=4):
    """Test the chasing lights algorithm leaves only top row."""
    print(f"\nTesting chasing lights algorithm ({num_tests} puzzles)...")

    failures = 0

    for i in range(num_tests):
        game = LightsOutHex(side_length)
        game.reset()

        # Randomize
        num_presses = random.randint(game.size // 3, game.size)
        pressed = set()
        for _ in range(num_presses):
            idx = random.randint(0, game.size - 1)
            if idx not in pressed:
                game.press(idx)
                pressed.add(idx)

        # Apply chasing lights
        steps = []
        test_game = game.copy()

        while True:
            # Find lowest lit cell
            lowest_lit = None
            lowest_row = -1

            for col in range(len(test_game.grid._col_lengths)):
                col_length = test_game.grid.get_col_length(col)
                for row in range(col_length - 1, 0, -1):
                    coord = HexCoord(col, row)
                    idx = test_game.grid.get_index(coord)
                    if test_game.state[idx] and row > lowest_row:
                        lowest_lit = coord
                        lowest_row = row
                        break

            if lowest_lit is None:
                break

            above_coord = HexCoord(lowest_lit.col, lowest_lit.row - 1)
            above_idx = test_game.grid.get_index(above_coord)
            steps.append(above_idx)
            test_game.press(above_idx)

        # Check only top row has lights
        lights_below_top = 0
        for col in range(len(test_game.grid._col_lengths)):
            col_length = test_game.grid.get_col_length(col)
            for row in range(1, col_length):
                coord = HexCoord(col, row)
                idx = test_game.grid.get_index(coord)
                if test_game.state[idx]:
                    lights_below_top += 1

        if lights_below_top > 0:
            failures += 1
            print(f"  Test {i + 1}: FAILED - {lights_below_top} lights below top row")
        else:
            top_lights = sum(
                1
                for c in test_game.grid.get_top_cells()
                if test_game.state[test_game.grid.get_index(c)]
            )
            print(f"  Test {i + 1}: OK - {top_lights} lights in top row")

    print(f"\nResults: {failures}/{num_tests} failures")
    return failures == 0


def analyze_top_row_patterns(side_length=4, num_samples=1000):
    """Analyze what patterns appear in top row after chasing lights."""
    print(f"\nAnalyzing top row patterns ({num_samples} samples)...")

    pattern_counts = {}

    for _ in range(num_samples):
        game = LightsOutHex(side_length)
        game.reset()

        # Randomize
        num_presses = random.randint(game.size // 3, game.size)
        pressed = set()
        for _ in range(num_presses):
            idx = random.randint(0, game.size - 1)
            if idx not in pressed:
                game.press(idx)
                pressed.add(idx)

        # Apply chasing lights
        test_game = game.copy()
        while True:
            lowest_lit = None
            lowest_row = -1

            for col in range(len(test_game.grid._col_lengths)):
                col_length = test_game.grid.get_col_length(col)
                for row in range(col_length - 1, 0, -1):
                    coord = HexCoord(col, row)
                    idx = test_game.grid.get_index(coord)
                    if test_game.state[idx] and row > lowest_row:
                        lowest_lit = coord
                        lowest_row = row
                        break

            if lowest_lit is None:
                break

            above_coord = HexCoord(lowest_lit.col, lowest_lit.row - 1)
            above_idx = test_game.grid.get_index(above_coord)
            test_game.press(above_idx)

        # Get top row pattern
        top_cells = test_game.grid.get_top_cells()
        pattern = tuple(test_game.state[test_game.grid.get_index(c)] for c in top_cells)

        if pattern not in pattern_counts:
            pattern_counts[pattern] = 0
        pattern_counts[pattern] += 1

    print(f"Found {len(pattern_counts)} unique top row patterns:")
    for pattern, count in sorted(pattern_counts.items(), key=lambda x: -x[1])[:10]:
        pattern_str = "".join("1" if p else "0" for p in pattern)
        print(f"  {pattern_str}: {count} times ({100 * count / num_samples:.1f}%)")

    # Check if all-zeros appears
    all_zeros = tuple(False for _ in range(len(top_cells)))
    if all_zeros in pattern_counts:
        print(f"\nAll-zeros pattern: {pattern_counts[all_zeros]} times")
    else:
        print("\nAll-zeros pattern never appeared!")


if __name__ == "__main__":
    print("=" * 60)
    print("Lights Out Hex Verification")
    print("=" * 60)

    # Test 1: Are random puzzles solvable?
    result1 = test_random_puzzle_solvable(num_tests=100, side_length=4)

    # Test 2: Does chasing lights leave only top row?
    result2 = test_chasing_lights_algorithm(num_tests=50, side_length=4)

    # Test 3: What patterns appear in top row?
    analyze_top_row_patterns(side_length=4, num_samples=1000)

    print("\n" + "=" * 60)
    if result1 and result2:
        print("All tests PASSED!")
    else:
        print("Some tests FAILED!")
    print("=" * 60)
