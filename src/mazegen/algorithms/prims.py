"""
Prim's maze generation algorithm.

Creates mazes with shorter dead-ends and more uniform structure.
Works by maintaining a frontier of walls and randomly selecting.

Time Complexity: O(W * H) average
Space Complexity: O(W * H) for the frontier
"""

import random
import time
from typing import List, Optional, Set, Tuple, Callable

from mazegen.cell import Cell

AnimationCallback = Callable[[List[List[Cell]], int, int, str], None]


def generate_prims(
    grid: List[List[Cell]],
    width: int,
    height: int,
    start: Tuple[int, int],
    pattern_cells: Set[Tuple[int, int]],
    animation_callback: Optional[AnimationCallback] = None,
    animation_delay: float = 0.02
) -> None:
    """
    Generate maze using Prim's algorithm.

    Algorithm:
    1. Start with a grid of walls
    2. Pick a random cell, mark as visited
    3. Add cell's walls to frontier
    4. While frontier not empty:
       a. Pick random wall from frontier
       b. If cell on other side is unvisited:
          - Remove wall
          - Mark cell as visited
          - Add its walls to frontier

    Args:
        grid: 2D list of Cell objects to modify.
        width: Maze width.
        height: Maze height.
        start: Starting cell coordinates.
        pattern_cells: Cells to avoid (42 pattern).
        animation_callback: Optional callback for animation.
        animation_delay: Delay between animation frames.
    """
    # Find valid starting cell
    sx, sy = start
    if (sx, sy) in pattern_cells:
        for y in range(height):
            for x in range(width):
                if (x, y) not in pattern_cells:
                    sx, sy = x, y
                    break
            else:
                continue
            break

    grid[sy][sx].visited = True

    # Frontier: list of (cell_x, cell_y, direction)
    frontier: List[Tuple[int, int, str]] = []

    # Add starting cell's walls to frontier
    for direction in ['N', 'E', 'S', 'W']:
        nx, ny = grid[sy][sx].get_neighbor_coords(direction)
        if (0 <= nx < width and 0 <= ny < height
                and (nx, ny) not in pattern_cells):
            frontier.append((sx, sy, direction))

    while frontier:
        # Pick random wall
        idx = random.randint(0, len(frontier) - 1)
        cx, cy, direction = frontier.pop(idx)

        # Get cell on other side
        nx, ny = grid[cy][cx].get_neighbor_coords(direction)

        if not (0 <= nx < width and 0 <= ny < height):
            continue
        if (nx, ny) in pattern_cells:
            continue

        neighbor = grid[ny][nx]
        if neighbor.visited:
            continue

        # Remove wall
        grid[cy][cx].remove_wall(direction)
        neighbor.remove_wall(Cell.OPPOSITE[direction])
        neighbor.visited = True

        if animation_callback:
            animation_callback(grid, nx, ny, "carving")
            time.sleep(animation_delay)

        # Add neighbor's walls to frontier
        for new_dir in ['N', 'E', 'S', 'W']:
            nnx, nny = neighbor.get_neighbor_coords(new_dir)
            if (0 <= nnx < width and 0 <= nny < height
                    and (nnx, nny) not in pattern_cells
                    and not grid[nny][nnx].visited):
                frontier.append((nx, ny, new_dir))
