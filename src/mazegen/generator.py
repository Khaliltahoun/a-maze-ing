"""
MazeGenerator - Orchestrates maze generation.

This module provides the main MazeGenerator class that coordinates
maze generation using different algorithms.
"""

import random
from typing import List, Optional, Set, Tuple, Callable

from mazegen.cell import Cell
from mazegen.maze import Maze
from mazegen.patterns import (
    can_fit_pattern,
    get_pattern_cells,
    MIN_WIDTH_FOR_PATTERN,
    MIN_HEIGHT_FOR_PATTERN
)
from mazegen.algorithms import ALGORITHMS

AnimationCallback = Callable[[List[List[Cell]], int, int, str], None]


class MazeGenerator:
    """
    Generates mazes using multiple algorithms.

    Supported algorithms:
    - 'backtracker': Recursive Backtracker (DFS) - long corridors
    - 'prims': Prim's algorithm - shorter dead-ends
    - 'kruskals': Kruskal's algorithm - uniform structure

    Example:
        >>> generator = MazeGenerator(width=20, height=15, seed=42)
        >>> maze = generator.generate(
        ...     entry=(0, 0),
        ...     exit=(19, 14),
        ...     perfect=True,
        ...     algorithm='backtracker'
        ... )
        >>> path = maze.solve()
    """

    ALGORITHMS = list(ALGORITHMS.keys())

    def __init__(
        self,
        width: int,
        height: int,
        seed: Optional[int] = None
    ) -> None:
        """
        Initialize the maze generator.

        Args:
            width: Maze width in cells (>= 2).
            height: Maze height in cells (>= 2).
            seed: Random seed for reproducibility.

        Raises:
            ValueError: If dimensions are too small.
        """
        if width < 2 or height < 2:
            raise ValueError(f"Maze must be at least 2x2, got {width}x{height}")

        self.width = width
        self.height = height
        self.seed = seed

        if seed is not None:
            random.seed(seed)

    def generate(
        self,
        entry: Tuple[int, int] = (0, 0),
        exit_pos: Tuple[int, int] = (0, 0),
        perfect: bool = True,
        algorithm: str = "backtracker",
        animate: bool = False,
        animation_callback: Optional[AnimationCallback] = None,
        animation_delay: float = 0.02
    ) -> Maze:
        """
        Generate a new maze.

        Args:
            entry: Entry coordinates (x, y).
            exit_pos: Exit coordinates (x, y).
            perfect: If True, single path; if False, adds loops.
            algorithm: 'backtracker', 'prims', or 'kruskals'.
            animate: Enable animation callbacks.
            animation_callback: Function for animation frames.
            animation_delay: Delay between frames in seconds.

        Returns:
            Generated Maze object.

        Raises:
            ValueError: If parameters are invalid.
        """
        # Validate
        if algorithm not in ALGORITHMS:
            raise ValueError(f"Unknown algorithm: {algorithm}")
        self._validate_coords(entry, "Entry")
        self._validate_coords(exit_pos, "Exit")
        if entry == exit_pos:
            raise ValueError("Entry and exit must be different")

        # Get pattern cells
        pattern_cells = get_pattern_cells(self.width, self.height)
        if entry in pattern_cells or exit_pos in pattern_cells:
            raise ValueError("Entry/exit conflicts with '42' pattern")

        # Create grid
        grid = [[Cell(x, y) for x in range(self.width)]
                for y in range(self.height)]

        # Mark pattern cells
        for x, y in pattern_cells:
            grid[y][x].is_pattern = True

        # Generate using selected algorithm
        anim_cb = animation_callback if animate else None
        algo_func = ALGORITHMS[algorithm]
        algo_func(
            grid, self.width, self.height, entry,
            pattern_cells, anim_cb, animation_delay
        )

        # Ensure connectivity
        self._ensure_connectivity(grid, pattern_cells)

        # Add loops for non-perfect maze
        if not perfect:
            self._add_loops(grid, pattern_cells)

        # Enforce borders
        self._enforce_borders(grid)

        # Break large open areas
        self._break_large_areas(grid, pattern_cells)

        return Maze(
            self.width, self.height, grid, entry,
            exit_pos, pattern_cells, self.seed, algorithm
        )

    def _validate_coords(self, coords: Tuple[int, int], name: str) -> None:
        x, y = coords
        if not (0 <= x < self.width and 0 <= y < self.height):
            raise ValueError(f"{name} {coords} out of bounds")

    def _ensure_connectivity(
        self,
        grid: List[List[Cell]],
        pattern_cells: Set[Tuple[int, int]]
    ) -> None:
        """Connect any isolated cells."""
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in pattern_cells or grid[y][x].visited:
                    continue
                for direction, (dx, dy) in Cell.DIRECTION_VECTORS.items():
                    nx, ny = x + dx, y + dy
                    if not (0 <= nx < self.width and 0 <= ny < self.height):
                        continue
                    if (nx, ny) in pattern_cells:
                        continue
                    if grid[ny][nx].visited:
                        grid[y][x].remove_wall(direction)
                        grid[ny][nx].remove_wall(Cell.OPPOSITE[direction])
                        grid[y][x].visited = True
                        break

    def _add_loops(
        self,
        grid: List[List[Cell]],
        pattern_cells: Set[Tuple[int, int]]
    ) -> None:
        """Add loops for non-perfect maze."""
        walls = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in pattern_cells:
                    continue
                if x + 1 < self.width and (x+1, y) not in pattern_cells:
                    if grid[y][x].has_wall('E'):
                        walls.append((x, y, 'E'))
                if y + 1 < self.height and (x, y+1) not in pattern_cells:
                    if grid[y][x].has_wall('S'):
                        walls.append((x, y, 'S'))

        num = max(1, len(walls) // 8)
        for x, y, d in random.sample(walls, min(num, len(walls))):
            dx, dy = Cell.DIRECTION_VECTORS[d]
            grid[y][x].remove_wall(d)
            grid[y+dy][x+dx].remove_wall(Cell.OPPOSITE[d])

    def _enforce_borders(self, grid: List[List[Cell]]) -> None:
        """Ensure border walls are present."""
        for x in range(self.width):
            grid[0][x].add_wall('N')
            grid[self.height-1][x].add_wall('S')
        for y in range(self.height):
            grid[y][0].add_wall('W')
            grid[y][self.width-1].add_wall('E')

    def _break_large_areas(
        self,
        grid: List[List[Cell]],
        pattern_cells: Set[Tuple[int, int]]
    ) -> None:
        """Break up 3x3 open areas."""
        for y in range(self.height - 2):
            for x in range(self.width - 2):
                if self._is_3x3_open(grid, x, y, pattern_cells):
                    if random.choice([True, False]):
                        grid[y+1][x+1].add_wall('S')
                        grid[y+2][x+1].add_wall('N')
                    else:
                        grid[y+1][x+1].add_wall('E')
                        grid[y+1][x+2].add_wall('W')

    def _is_3x3_open(
        self,
        grid: List[List[Cell]],
        x: int,
        y: int,
        pattern_cells: Set[Tuple[int, int]]
    ) -> bool:
        for dy in range(3):
            for dx in range(3):
                if (x+dx, y+dy) in pattern_cells:
                    return False
        for dy in range(3):
            for dx in range(2):
                if grid[y+dy][x+dx].has_wall('E'):
                    return False
        for dy in range(2):
            for dx in range(3):
                if grid[y+dy][x+dx].has_wall('S'):
                    return False
        return True

    def can_fit_42_pattern(self) -> bool:
        return can_fit_pattern(self.width, self.height)

    @staticmethod
    def minimum_size_for_pattern() -> Tuple[int, int]:
        return (MIN_WIDTH_FOR_PATTERN, MIN_HEIGHT_FOR_PATTERN)

    @staticmethod
    def available_algorithms() -> List[str]:
        return list(ALGORITHMS.keys())
