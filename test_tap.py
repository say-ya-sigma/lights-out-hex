"""Test tap behavior"""

from lights_out_hex.grid import HexGrid, HexCoord
from lights_out_hex.game import LightsOutHex

# Create game
game = LightsOutHex(4)
game.reset()

print("Grid structure:")
for col in range(7):
    length = game.grid.get_col_length(col)
    cells = game.grid.get_col_cells(col)
    print(f"Col {col}: {length} cells - {cells}")

print("\n" + "=" * 50)

# Test: Press each cell and see what lights up
print("\nTesting press behavior (pressing each top cell):")
for col in range(7):
    game.reset()
    coord = HexCoord(col, 0)  # Top cell
    idx = game.grid.get_index(coord)
    game.press(idx)

    # Find all lit cells
    lit = [i for i, s in enumerate(game.state) if s]
    lit_coords = [game.grid.get_coord(i) for i in lit]
    print(f"Press ({col},0) -> lights: {lit_coords}")

print("\n" + "=" * 50)

# Test chasing lights manually
print("\nManual chasing lights test:")
game.reset()
# Press some cells to create pattern
game.press(10)
game.press(20)
game.press(30)

print("Initial state:")
for col in range(7):
    col_cells = game.grid.get_col_cells(col)
    states = []
    for c in col_cells:
        idx = game.grid.get_index(c)
        states.append("1" if game.state[idx] else "0")
    print(f"Col {col}: {''.join(states)}")

print("\nPressing cells above lowest lit cells...")
# Find lowest lit and press above
for _ in range(5):
    lowest = None
    lowest_row = -1
    for col in range(7):
        col_len = game.grid.get_col_length(col)
        for row in range(col_len - 1, 0, -1):
            c = HexCoord(col, row)
            idx = game.grid.get_index(c)
            if game.state[idx] and row > lowest_row:
                lowest = c
                lowest_row = row

    if lowest is None:
        print("No more lights below top")
        break

    print(f"  Lowest lit: {lowest}, pressing above...")
    above = HexCoord(lowest.col, lowest.row - 1)
    game.press(game.grid.get_index(above))

    # Show state
    for col in range(7):
        col_cells = game.grid.get_col_cells(col)
        states = []
        for c in col_cells:
            idx = game.grid.get_index(c)
            states.append("1" if game.state[idx] else "0")
        print(f"    Col {col}: {''.join(states)}")
