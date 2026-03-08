"""
Kruskal's maze generation algorithm.

Creates very uniform mazes using Union-Find to prevent cycles.
Randomly selects walls to remove while maintaining connectivity.

Time Complexity: O(W * H * α(W*H)) ≈ O(W * H)
Space Complexity: O(W * H) for Union-Find and wall list
"""

import random
import time
from typing import List, Optional, Set, Tuple, Callable

from mazegen.cell import Cell
from mazegen.union_find import UnionFind

AnimationCallback = Callable[[List[List[Cell]], int, int, str], None]


def generate_kruskals(
    grid: List[List[Cell]],
    width: int,
    height: int,
    start: Tuple[int, int],
    pattern_cells: Set[Tuple[int, int]],
    animation_callback: Optional[AnimationCallback] = None,
    animation_delay: float = 0.02
) -> None:
    """
    Generate maze using Kruskal's algorithm.

    Algorithm:
    1. Create list of all walls
    2. Create Union-Find for all cells
    3. Shuffle walls randomly
    4. For each wall:
       - If cells on both sides are in different sets:
         - Remove wall
         - Unite the sets

    Args:
        grid: 2D list of Cell objects to modify.
        width: Maze width.
        height: Maze height.
        start: Starting cell coordinates (unused but kept for API).
        pattern_cells: Cells to avoid (42 pattern).
        animation_callback: Optional callback for animation.
        animation_delay: Delay between animation frames.
    """
    # Create Union-Find
    total_cells = width * height
    uf = UnionFind(total_cells)

    def cell_id(x: int, y: int) -> int:
        return y * width + x

    # Create list of all removable walls
    walls: List[Tuple[int, int, int, int, str]] = []

    for y in range(height):
        for x in range(width):
            if (x, y) in pattern_cells:
                continue

            # East wall
            if x + 1 < width and (x + 1, y) not in pattern_cells:
                walls.append((x, y, x + 1, y, 'E'))

            # South wall
            if y + 1 < height and (x, y + 1) not in pattern_cells:
                walls.append((x, y, x, y + 1, 'S'))

    # Shuffle for randomness
    random.shuffle(walls)

    # Process walls
    for x1, y1, x2, y2, direction in walls:
        id1 = cell_id(x1, y1)
        id2 = cell_id(x2, y2)

        # If not connected, remove wall
        if uf.union(id1, id2):
            grid[y1][x1].remove_wall(direction)
            grid[y2][x2].remove_wall(Cell.OPPOSITE[direction])
            grid[y1][x1].visited = True
            grid[y2][x2].visited = True

            if animation_callback:
                animation_callback(grid, x2, y2, "carving")
                time.sleep(animation_delay)
