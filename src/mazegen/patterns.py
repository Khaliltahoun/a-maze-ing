"""
Patterns module - Generates the "42" pattern for the maze.

The "42" pattern is drawn using fully enclosed cells (all 4 walls closed).
These cells are isolated from the rest of the maze and serve as visual
markers that identify this as a 42 School project.

The pattern is placed near the center of the maze to ensure visibility.
"""

from typing import List, Set, Tuple


# The "42" pattern represented as a 2D array
# 1 = fully enclosed cell (part of pattern)
# 0 = normal maze cell
#
# Pattern dimensions: 7 wide x 5 tall
# The "4" is 3 wide, the "2" is 3 wide, with 1 cell gap
PATTERN_42: List[List[int]] = [
    [1, 0, 1, 0, 1, 1, 1],  # Row 0:  *   *   * * *
    [1, 0, 1, 0, 0, 0, 1],  # Row 1:  *   *       *
    [1, 1, 1, 0, 1, 1, 1],  # Row 2:  * * *   * * *
    [0, 0, 1, 0, 1, 0, 0],  # Row 3:      *   *
    [0, 0, 1, 0, 1, 1, 1],  # Row 4:      *   * * *
]

# Pattern dimensions
PATTERN_WIDTH: int = 7
PATTERN_HEIGHT: int = 5

# Minimum maze size required to fit the "42" pattern
# We need some margin around the pattern for corridors
MIN_WIDTH_FOR_PATTERN: int = PATTERN_WIDTH + 4   # 11 cells
MIN_HEIGHT_FOR_PATTERN: int = PATTERN_HEIGHT + 4  # 9 cells


def can_fit_pattern(width: int, height: int) -> bool:
    """
    Check if the maze is large enough to contain the "42" pattern.

    The pattern needs some margin around it for the maze corridors,
    so we require the maze to be at least 11x9 cells.

    Args:
        width: Maze width in cells.
        height: Maze height in cells.

    Returns:
        True if pattern can fit, False otherwise.
    """
    return width >= MIN_WIDTH_FOR_PATTERN and height >= MIN_HEIGHT_FOR_PATTERN


def get_pattern_cells(
    width: int,
    height: int
) -> Set[Tuple[int, int]]:
    """
    Calculate the coordinates of cells that form the "42" pattern.

    The pattern is centered in the maze. Each coordinate returned
    should have a fully enclosed cell (all 4 walls closed).

    Args:
        width: Maze width in cells.
        height: Maze height in cells.

    Returns:
        Set of (x, y) coordinates that are part of the pattern.
        Empty set if maze is too small.

    Example:
        >>> cells = get_pattern_cells(20, 15)
        >>> (10, 5) in cells  # Depends on centering
        True
    """
    # Check if pattern can fit
    if not can_fit_pattern(width, height):
        return set()

    # Calculate top-left corner to center the pattern
    # We want the pattern roughly in the center of the maze
    start_x = (width - PATTERN_WIDTH) // 2
    start_y = (height - PATTERN_HEIGHT) // 2

    pattern_cells: Set[Tuple[int, int]] = set()

    # Iterate through the pattern and convert to maze coordinates
    for py, row in enumerate(PATTERN_42):
        for px, value in enumerate(row):
            if value == 1:
                # This cell is part of the "42" pattern
                maze_x = start_x + px
                maze_y = start_y + py
                pattern_cells.add((maze_x, maze_y))

    return pattern_cells


def get_pattern_bounds(
    width: int,
    height: int
) -> Tuple[int, int, int, int]:
    """
    Get the bounding box of the "42" pattern in the maze.

    Returns:
        Tuple of (min_x, min_y, max_x, max_y) defining the bounds.
        Returns (-1, -1, -1, -1) if pattern doesn't fit.
    """
    if not can_fit_pattern(width, height):
        return (-1, -1, -1, -1)

    start_x = (width - PATTERN_WIDTH) // 2
    start_y = (height - PATTERN_HEIGHT) // 2

    return (
        start_x,
        start_y,
        start_x + PATTERN_WIDTH - 1,
        start_y + PATTERN_HEIGHT - 1
    )


def is_adjacent_to_pattern(
    x: int,
    y: int,
    pattern_cells: Set[Tuple[int, int]]
) -> bool:
    """
    Check if a cell is directly adjacent to any pattern cell.

    This is useful for ensuring the maze connects properly around
    the isolated "42" pattern cells.

    Args:
        x: X-coordinate to check.
        y: Y-coordinate to check.
        pattern_cells: Set of pattern cell coordinates.

    Returns:
        True if the cell is adjacent to a pattern cell.
    """
    if (x, y) in pattern_cells:
        return False

    # Check all 4 cardinal directions
    for dx, dy in [(0, -1), (1, 0), (0, 1), (-1, 0)]:
        if (x + dx, y + dy) in pattern_cells:
            return True

    return False


def get_pattern_visualization() -> str:
    """
    Return a string visualization of the "42" pattern.

    Useful for debugging and documentation.

    Returns:
        Multi-line string showing the pattern.
    """
    lines = []
    for row in PATTERN_42:
        line = ''.join('#' if cell else '.' for cell in row)
        lines.append(line)
    return '\n'.join(lines)
