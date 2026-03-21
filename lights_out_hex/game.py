"""Lights Out game logic and solver."""

import random
from typing import List, Optional, Tuple
import copy

from .grid import HexCoord, HexGrid


class LightsOutHex:
    """Hexagonal Lights Out game."""
    
    def __init__(self, side_length: int = 4):
        """Initialize game with hexagonal grid.
        
        Args:
            side_length: Number of cells on each edge.
        """
        self.grid = HexGrid(side_length)
        self.size = len(self.grid)
        self.state = [False] * self.size
        self._build_transition_matrix()
    
    def _build_transition_matrix(self):
        """Build the transition matrix for the game (GF(2))."""
        n = self.size
        # Matrix where pressing cell j affects cell i
        self.matrix = [[0] * n for _ in range(n)]
        
        for j, coord in enumerate(self.grid.cells):
            affected = self.grid.get_all_neighbors(coord)
            for aff_coord in affected:
                i = self.grid.get_index(aff_coord)
                self.matrix[i][j] = 1
    
    def press(self, index: int) -> None:
        """Press a cell to toggle it and its neighbors.
        
        Args:
            index: Index of the cell to press.
        """
        coord = self.grid.get_coord(index)
        affected = self.grid.get_all_neighbors(coord)
        for aff_coord in affected:
            i = self.grid.get_index(aff_coord)
            self.state[i] = not self.state[i]
    
    def press_coord(self, q: int, r: int) -> None:
        """Press a cell by its coordinates.
        
        Args:
            q: q coordinate
            r: r coordinate
        """
        coord = HexCoord(q, r)
        if self.grid.is_valid(coord):
            self.press(self.grid.get_index(coord))
    
    def is_solved(self) -> bool:
        """Check if all lights are off."""
        return not any(self.state)
    
    def randomize(self, seed: Optional[int] = None) -> None:
        """Randomize the board state."""
        if seed is not None:
            random.seed(seed)
        self.state = [random.choice([True, False]) for _ in range(self.size)]
    
    def reset(self) -> None:
        """Reset all lights to off."""
        self.state = [False] * self.size
    
    def copy(self) -> 'LightsOutHex':
        """Create a copy of the game."""
        new_game = LightsOutHex(self.grid.side_length)
        new_game.state = self.state.copy()
        return new_game
    
    def get_state(self) -> List[bool]:
        """Get current state as list of booleans."""
        return self.state.copy()
    
    def set_state(self, state: List[bool]) -> None:
        """Set the state from a list of booleans."""
        if len(state) != self.size:
            raise ValueError(f"State must have {self.size} elements")
        self.state = list(state)


class LightsOutSolver:
    """Solver for Lights Out using Gaussian elimination over GF(2)."""
    
    def __init__(self, game: LightsOutHex):
        """Initialize solver for a game instance.
        
        Args:
            game: The Lights Out game to solve.
        """
        self.game = game
        self.grid = game.grid
        self.n = game.size
    
    def solve(self) -> Optional[List[int]]:
        """Solve the current state and return the solution.
        
        Returns:
            List of cell indices to press, or None if no solution exists.
        """
        # Build augmented matrix [A | b] where Ax = b (mod 2)
        # A is the transition matrix, b is the current state
        matrix = [row.copy() for row in self.game.matrix]
        b = [1 if s else 0 for s in self.game.state]
        
        # Perform Gaussian elimination over GF(2)
        solution = self._gaussian_elimination(matrix, b)
        
        if solution is None:
            return None
        
        # Convert to list of indices to press
        presses = [i for i, val in enumerate(solution) if val == 1]
        return presses
    
    def _gaussian_elimination(self, A: List[List[int]], b: List[int]) -> Optional[List[int]]:
        """Perform Gaussian elimination over GF(2).
        
        Args:
            A: Coefficient matrix (n x n)
            b: Right-hand side vector (n)
        
        Returns:
            Solution vector x where Ax = b (mod 2), or None if no solution.
        """
        n = len(A)
        
        # Augmented matrix
        aug = [A[i] + [b[i]] for i in range(n)]
        
        # Forward elimination
        row = 0
        for col in range(n):
            # Find pivot
            pivot = None
            for i in range(row, n):
                if aug[i][col] == 1:
                    pivot = i
                    break
            
            if pivot is None:
                continue
            
            # Swap rows
            aug[row], aug[pivot] = aug[pivot], aug[row]
            
            # Eliminate
            for i in range(n):
                if i != row and aug[i][col] == 1:
                    for j in range(col, n + 1):
                        aug[i][j] ^= aug[row][j]
            
            row += 1
        
        # Check for inconsistency
        for i in range(row, n):
            if aug[i][n] == 1:
                return None
        
        # Back substitution
        x = [0] * n
        for i in range(row - 1, -1, -1):
            # Find leading 1
            leading_col = None
            for j in range(n):
                if aug[i][j] == 1:
                    leading_col = j
                    break
            
            if leading_col is not None:
                x[leading_col] = aug[i][n]
                for j in range(leading_col + 1, n):
                    if aug[i][j] == 1:
                        x[leading_col] ^= x[j]
        
        return x
    
    def find_all_solutions(self) -> List[List[int]]:
        """Find all possible solutions.
        
        Returns:
            List of all solutions, where each solution is a list of indices to press.
        """
        # First find one solution
        particular = self.solve()
        if particular is None:
            return []
        
        # Find null space of the matrix
        null_space = self._find_null_space()
        
        # All solutions = particular + linear combinations of null space vectors
        solutions = []
        
        # Generate all combinations of null space vectors
        from itertools import combinations
        for r in range(len(null_space) + 1):
            for combo in combinations(range(len(null_space)), r):
                solution = particular.copy()
                for idx in combo:
                    solution = self._xor_vectors(solution, null_space[idx])
                solutions.append(sorted(set(solution)))
        
        # Remove duplicates
        unique = []
        seen = set()
        for sol in solutions:
            key = tuple(sorted(sol))
            if key not in seen:
                seen.add(key)
                unique.append(sol)
        
        return unique
    
    def _find_null_space(self) -> List[List[int]]:
        """Find the null space of the transition matrix."""
        n = self.n
        A = [row.copy() for row in self.game.matrix]
        
        # Row reduce to find free variables
        row = 0
        pivot_cols = []
        for col in range(n):
            pivot = None
            for i in range(row, n):
                if A[i][col] == 1:
                    pivot = i
                    break
            
            if pivot is None:
                continue
            
            A[row], A[pivot] = A[pivot], A[row]
            pivot_cols.append(col)
            
            for i in range(n):
                if i != row and A[i][col] == 1:
                    for j in range(col, n):
                        A[i][j] ^= A[row][j]
            
            row += 1
        
        # Free variables are non-pivot columns
        free_cols = [j for j in range(n) if j not in pivot_cols]
        
        # For each free variable, set it to 1 and solve for pivot variables
        null_vectors = []
        for free_col in free_cols:
            x = [0] * n
            x[free_col] = 1
            
            # Back substitute to find pivot variables
            for i in range(len(pivot_cols) - 1, -1, -1):
                col = pivot_cols[i]
                val = 0
                for j in range(col + 1, n):
                    val ^= A[i][j] * x[j]
                x[col] = val
            
            # Convert to list of indices where x[j] = 1
            vec = [j for j in range(n) if x[j] == 1]
            null_vectors.append(vec)
        
        return null_vectors
    
    def _xor_vectors(self, v1: List[int], v2: List[int]) -> List[int]:
        """XOR two vectors represented as lists of indices."""
        set1 = set(v1)
        set2 = set(v2)
        # XOR = (A - B) ∪ (B - A) = (A ∪ B) - (A ∩ B)
        result = list((set1 | set2) - (set1 & set2))
        return sorted(result)
    
    def get_min_solution(self) -> Optional[List[int]]:
        """Get the solution with minimum number of presses.
        
        Returns:
            Solution with minimum presses, or None if no solution exists.
        """
        all_solutions = self.find_all_solutions()
        if not all_solutions:
            return None
        return min(all_solutions, key=len)
