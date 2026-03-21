"""Test right side cells (col 5,6)"""

from lights_out_hex.grid import HexCoord
from lights_out_hex.game import LightsOutHex

game = LightsOutHex(4)
game.reset()

print("Right side tests (col 5,6):")
for col in [5, 6]:
    print(f"\nCol {col}:")
    for row in range(game.grid.get_col_length(col)):
        game.reset()
        coord = HexCoord(col, row)
        game.press(game.grid.get_index(coord))
        lit = [game.grid.get_coord(i) for i, s in enumerate(game.state) if s]
        print(f"  ({col},{row}): {lit}")
