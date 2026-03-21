"""Hexagonal grid implementation with vertical column coordinates."""

from dataclasses import dataclass
from typing import List, Set, Tuple


@dataclass(frozen=True)
class HexCoord:
    """Vertical column coordinates (col, row).

    For side=4, columns are (from left):
    Col 0: 4 cells (rows 0-3)
    Col 1: 3 cells (rows 0-2)
    Col 2: 4 cells (rows 0-3)
    Col 3: 3 cells (rows 0-2)
    Col 4: 4 cells (rows 0-3)
    Col 5: 3 cells (rows 0-2)
    Col 6: 4 cells (rows 0-3)

    Row 0 is top, row increases downward.
    """

    col: int  # Column index (0 = leftmost)
    row: int  # Row index within column (0 = top)

    def __repr__(self):
        return f"HexCoord({self.col},{self.row})"


class HexGrid:
    """Hexagonal grid with vertical column layout."""

    def __init__(self, side_length: int = 4):
        """Initialize hex grid with given side length.

        Args:
            side_length: Base number of cells (determines grid size).
                        For side_length=4: columns alternate between 4 and 3 cells.
        """
        self.side_length = side_length
        self.cells: List[HexCoord] = []
        self._col_lengths: List[int] = []
        self._build_grid()

    def _build_grid(self):
        """Build the hexagonal grid with diamond-shaped column lengths.

        For side_length=4: columns are [4, 5, 6, 7, 6, 5, 4]
        The middle column is the longest (2*side_length - 1)
        """
        num_cols = 2 * self.side_length - 1
        mid = self.side_length - 1  # Middle column index

        for i in range(num_cols):
            # Distance from middle
            dist = abs(i - mid)
            # Length decreases as we move away from center
            length = (2 * self.side_length - 1) - dist
            self._col_lengths.append(length)

        # Create cells for each column
        for col_idx, length in enumerate(self._col_lengths):
            for row_idx in range(length):
                self.cells.append(HexCoord(col_idx, row_idx))

        self._coord_to_index = {coord: i for i, coord in enumerate(self.cells)}
        self._index_to_coord = {i: coord for i, coord in enumerate(self.cells)}

    def get_col_length(self, col: int) -> int:
        """Get number of cells in a given column."""
        if 0 <= col < len(self._col_lengths):
            return self._col_lengths[col]
        return 0

    def __len__(self) -> int:
        return len(self.cells)

    def get_index(self, coord: HexCoord) -> int:
        """Get index of coordinate in the grid."""
        return self._coord_to_index[coord]

    def get_coord(self, index: int) -> HexCoord:
        """Get coordinate at given index."""
        return self._index_to_coord[index]

    def is_valid(self, coord: HexCoord) -> bool:
        """Check if coordinate is within the grid."""
        return coord in self._coord_to_index

    def _get_neighbor_coords(self, coord: HexCoord) -> List[HexCoord]:
        """Get neighboring coordinates in this column-based system.

        For [4,5,6,7,6,5,4] pattern with center column (3) as reference:
        - Moving left from center: each column is shorter, connects at bottom
        - Moving right from center: each column is shorter, connects at bottom

        Visual layout (top-aligned):
        Col 4(6):  o . . . . .   <- row 0-5
        Col 5(5):   o . . . .    <- row 0-4 (visual: between rows 0-1 of col 4)
        Col 6(4):    o . . .     <- row 0-3 (visual: between rows 1-2 of col 5)

        Rule:
        - If adjacent column is LONGER: connect to row and row+1 (downward diagonal)
        - If adjacent column is SHORTER: connect to row and row-1 (upward diagonal)
        - If same length: connect to row (no diagonal)
        """
        neighbors = []
        col, row = coord.col, coord.row
        my_length = self._col_lengths[col]

        # Same column neighbors
        if row > 0:
            neighbors.append(HexCoord(col, row - 1))  # Above
        if row < my_length - 1:
            neighbors.append(HexCoord(col, row + 1))  # Below

        # Left column (col - 1)
        if col > 0:
            left_length = self._col_lengths[col - 1]
            if row < left_length:
                neighbors.append(HexCoord(col - 1, row))  # Same row
            # Diagonal depends on relative lengths
            if left_length > my_length:
                # Left column is longer: diagonal goes down (row+1)
                if row + 1 < left_length:
                    neighbors.append(HexCoord(col - 1, row + 1))
            elif left_length < my_length:
                # Left column is shorter: diagonal goes up (row-1)
                if row > 0 and row - 1 < left_length:
                    neighbors.append(HexCoord(col - 1, row - 1))

        # Right column (col + 1)
        if col < len(self._col_lengths) - 1:
            right_length = self._col_lengths[col + 1]
            if row < right_length:
                neighbors.append(HexCoord(col + 1, row))  # Same row
            # Diagonal depends on relative lengths
            if right_length > my_length:
                # Right column is longer: diagonal goes down (row+1)
                if row + 1 < right_length:
                    neighbors.append(HexCoord(col + 1, row + 1))
            elif right_length < my_length:
                # Right column is shorter: diagonal goes up (row-1)
                if row > 0 and row - 1 < right_length:
                    neighbors.append(HexCoord(col + 1, row - 1))

        return neighbors

    def get_neighbors(self, coord: HexCoord) -> List[HexCoord]:
        """Get valid neighbors of a coordinate."""
        return [n for n in self._get_neighbor_coords(coord) if self.is_valid(n)]

    def get_all_neighbors(self, coord: HexCoord) -> List[HexCoord]:
        """Get all neighbors including the cell itself (for lights out effect)."""
        neighbors = self.get_neighbors(coord)
        return neighbors + [coord]

    def get_col_cells(self, col: int) -> List[HexCoord]:
        """Get all cells in a given column."""
        if col < 0 or col >= len(self._col_lengths):
            return []
        return [HexCoord(col, row) for row in range(self._col_lengths[col])]

    def get_top_cells(self) -> List[HexCoord]:
        """Get cells at the top of each column (row=0)."""
        return [
            HexCoord(col, 0)
            for col in range(len(self._col_lengths))
            if self._col_lengths[col] > 0
        ]

    def get_bottom_cells(self) -> List[HexCoord]:
        """Get cells at the bottom of each column."""
        return [
            HexCoord(col, self._col_lengths[col] - 1)
            for col in range(len(self._col_lengths))
        ]

    def get_cells_by_row(self, row: int) -> List[HexCoord]:
        """Get all cells at a given row index across all columns."""
        result = []
        for col in range(len(self._col_lengths)):
            if row < self._col_lengths[col]:
                result.append(HexCoord(col, row))
        return result
