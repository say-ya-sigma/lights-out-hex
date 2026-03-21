"""Test tap behavior for cell (0,0)"""

from lights_out_hex.grid import HexGrid, HexCoord
from lights_out_hex.game import LightsOutHex

game = LightsOutHex(4)
game.reset()

# Test (0,0)
coord = HexCoord(0, 0)
idx = game.grid.get_index(coord)
print(f"Testing press at (0,0):")

game.press(idx)

lit = [game.grid.get_coord(i) for i, s in enumerate(game.state) if s]
print(f"  Lit cells: {lit}")
print(f"  Expected: (0,0), (0,1), (1,0), (1,1)")

# Check neighbors
neighbors = game.grid.get_neighbors(coord)
print(f"\n  Neighbors: {neighbors}")
