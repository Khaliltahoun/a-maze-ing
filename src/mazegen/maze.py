"""
Maze module - Represents a generated maze.

This class holds the maze grid and provides methods to access
the structure, find solutions, and export to various formats.
"""

from typing import List, Optional, Set, Tuple

from mazegen.cell import Cell
from mazegen.solver import solve_maze, path_to_directions


class Maze:
    """
    Represents a generated maze.

    The maze is stored as a 2D grid of Cell objects. Each cell
    has walls in four directions (N, E, S, W) and can be part
    of the "42" pattern.

    Attributes:
        width: Number of columns in the maze.
        height: Number of rows in the maze.
        grid: 2D list of Cell objects (grid[y][x]).
        entry: Entry coordinates (x, y).
        exit: Exit coordinates (x, y).
        pattern_cells: Set of coordinates that form the "42" pattern.
        seed: Random seed used for generation.
        algorithm: Name of algorithm used for generation.

    Example:
        >>> maze = Maze(width=10, height=10, grid=grid, ...)
        >>> path = maze.solve()
        >>> directions = maze.get_solution_directions()
    """

    def __init__(
        self,
        width: int,
        height: int,
        grid: List[List[Cell]],
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int],
        pattern_cells: Set[Tuple[int, int]],
        seed: Optional[int],
        algorithm: str = "backtracker"
    ) -> None:
        """
        Initialize a Maze object.

        Args:
            width: Maze width in cells.
            height: Maze height in cells.
            grid: 2D list of Cell objects.
            entry: Entry coordinates (x, y).
            exit_pos: Exit coordinates (x, y).
            pattern_cells: Set of "42" pattern cell coordinates.
            seed: Random seed used for generation.
            algorithm: Name of generation algorithm used.
        """
        self.width = width
        self.height = height
        self.grid = grid
        self.entry = entry
        self.exit = exit_pos
        self.pattern_cells = pattern_cells
        self.seed = seed
        self.algorithm = algorithm

    def solve(
        self,
        start: Optional[Tuple[int, int]] = None,
        end: Optional[Tuple[int, int]] = None
    ) -> Optional[List[Tuple[int, int]]]:
        """
        Find the shortest path through the maze using BFS.

        Args:
            start: Starting position (defaults to entry).
            end: Ending position (defaults to exit).

        Returns:
            List of (x, y) coordinates forming the path,
            or None if no path exists.
        """
        if start is None:
            start = self.entry
        if end is None:
            end = self.exit

        return solve_maze(self.grid, start, end)

    def get_solution_directions(self) -> str:
        """
        Get the solution as a string of direction letters.

        Returns:
            String of N, E, S, W letters representing the path.
            Empty string if no solution exists.
        """
        path = self.solve()
        if path is None:
            return ""
        return path_to_directions(path)

    def get_cell(self, x: int, y: int) -> Cell:
        """
        Get the cell at the given coordinates.

        Args:
            x: Column index.
            y: Row index.

        Returns:
            The Cell at (x, y).

        Raises:
            IndexError: If coordinates are out of bounds.
        """
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise IndexError(f"Coordinates ({x}, {y}) out of bounds")
        return self.grid[y][x]

    def to_hex_rows(self) -> List[str]:
        """
        Convert the maze to hexadecimal row strings.

        Each row is a string of hex characters, one per cell.
        The hex value encodes which walls are present.

        Returns:
            List of strings, one per row.
        """
        rows: List[str] = []
        for row in self.grid:
            hex_row = ''.join(cell.to_hex() for cell in row)
            rows.append(hex_row)
        return rows

    def is_valid(self) -> bool:
        """
        Check if the maze is valid (has a solution).

        Returns:
            True if a path exists from entry to exit.
        """
        return self.solve() is not None

    def __repr__(self) -> str:
        """Return string representation."""
        return (
            f"Maze({self.width}x{self.height}, "
            f"entry={self.entry}, exit={self.exit}, "
            f"algorithm={self.algorithm})"
        )
