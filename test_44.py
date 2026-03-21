"""Test tap behavior for specific cell (4,4)"""

from lights_out_hex.grid import HexGrid, HexCoord
from lights_out_hex.game import LightsOutHex

# Create game
game = LightsOutHex(4)
game.reset()

print("Column lengths:", game.grid._col_lengths)
print()

# Test (4,4)
coord = HexCoord(4, 4)
idx = game.grid.get_index(coord)
print(f"Testing press at (4,4):")
print(f"  Index: {idx}")
print(f"  Column 4 length: {game.grid.get_col_length(4)}")
print(f"  Column 3 length: {game.grid.get_col_length(3)}")
print(f"  Column 5 length: {game.grid.get_col_length(5)}")

game.press(idx)

# Find all lit cells
lit = [game.grid.get_coord(i) for i, s in enumerate(game.state) if s]
print(f"\n  Lit cells: {lit}")
print(f"\n  Expected: (3,3), (3,4), (4,3), (4,4), (4,5), (5,3), (5,4)")

# Check neighbors
neighbors = game.grid.get_neighbors(coord)
print(f"\n  Neighbors of (4,4): {neighbors}")

# Test all cells in col 4
print("\n\nTesting all cells in col 4:")
for row in range(6):
    game.reset()
    c = HexCoord(4, row)
    game.press(game.grid.get_index(c))
    lit = [game.grid.get_coord(i) for i, s in enumerate(game.state) if s]
    print(f"  ({4},{row}): {lit}")
