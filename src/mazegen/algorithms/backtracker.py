"""
Recursive Backtracker (DFS) maze generation algorithm.

Creates long, winding corridors with a river-like texture.
Good for visually appealing and challenging mazes.

Time Complexity: O(W * H)
Space Complexity: O(W * H) for the stack
"""

import random
import time
from typing import List, Optional, Set, Tuple, Callable

from mazegen.cell import Cell

AnimationCallback = Callable[[List[List[Cell]], int, int, str], None]


def generate_backtracker(
    grid: List[List[Cell]],
    width: int,
    height: int,
    start: Tuple[int, int],
    pattern_cells: Set[Tuple[int, int]],
    animation_callback: Optional[AnimationCallback] = None,
    animation_delay: float = 0.02
) -> None:
    """
    Generate maze using Recursive Backtracker (DFS) algorithm.

    Algorithm:
    1. Start at a cell, mark as visited, push to stack
    2. While stack not empty:
       a. Get current cell from top of stack
       b. If current has unvisited neighbors:
          - Choose random unvisited neighbor
          - Remove wall between current and neighbor
          - Push neighbor to stack
       c. Else: pop from stack (backtrack)

    Args:
        grid: 2D list of Cell objects to modify.
        width: Maze width.
        height: Maze height.
        start: Starting cell coordinates.
        pattern_cells: Cells to avoid (42 pattern).
        animation_callback: Optional callback for animation.
        animation_delay: Delay between animation frames.
    """
    # Find valid starting cell (not in pattern)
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

    # Iterative DFS with explicit stack
    stack: List[Tuple[int, int]] = [(sx, sy)]
    grid[sy][sx].visited = True

    while stack:
        cx, cy = stack[-1]
        cell = grid[cy][cx]

        if animation_callback:
            animation_callback(grid, cx, cy, "visiting")
            time.sleep(animation_delay)

        # Get unvisited neighbors
        neighbors = _get_unvisited_neighbors(
            grid, width, height, cx, cy, pattern_cells
        )

        if neighbors:
            # Choose random neighbor
            direction, (nx, ny) = random.choice(neighbors)

            # Remove walls
            cell.remove_wall(direction)
            neighbor = grid[ny][nx]
            neighbor.remove_wall(Cell.OPPOSITE[direction])

            neighbor.visited = True
            stack.append((nx, ny))

            if animation_callback:
                animation_callback(grid, nx, ny, "carving")
                time.sleep(animation_delay)
        else:
            # Backtrack
            stack.pop()
            if animation_callback and stack:
                bx, by = stack[-1]
                animation_callback(grid, bx, by, "backtracking")
                time.sleep(animation_delay / 2)


def _get_unvisited_neighbors(
    grid: List[List[Cell]],
    width: int,
    height: int,
    x: int,
    y: int,
    pattern_cells: Set[Tuple[int, int]]
) -> List[Tuple[str, Tuple[int, int]]]:
    """Get unvisited neighbors not in pattern."""
    neighbors: List[Tuple[str, Tuple[int, int]]] = []

    for direction, (dx, dy) in Cell.DIRECTION_VECTORS.items():
        nx, ny = x + dx, y + dy

        if not (0 <= nx < width and 0 <= ny < height):
            continue
        if (nx, ny) in pattern_cells:
            continue
        if grid[ny][nx].visited:
            continue

        neighbors.append((direction, (nx, ny)))

    return neighbors
