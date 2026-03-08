"""
Solver module - Finds the shortest path through the maze.

Uses Breadth-First Search (BFS) to find the shortest path from
entry to exit. BFS guarantees the shortest path in an unweighted
graph (maze where each step has equal cost).

Time Complexity: O(V + E) where V = cells, E = passages
Space Complexity: O(V) for the queue and visited set
"""

from collections import deque
from typing import List, Optional, Tuple, Dict

from mazegen.cell import Cell


def solve_maze(
    grid: List[List[Cell]],
    start: Tuple[int, int],
    end: Tuple[int, int]
) -> Optional[List[Tuple[int, int]]]:
    """
    Find the shortest path through the maze using BFS.

    BFS explores cells level by level, guaranteeing that the first
    path found to the exit is the shortest. This is because all
    edges (passages) have equal weight.

    Args:
        grid: 2D list of Cell objects representing the maze.
              grid[y][x] gives the cell at column x, row y.
        start: Starting coordinates (x, y) - typically the entry.
        end: Target coordinates (x, y) - typically the exit.

    Returns:
        List of (x, y) coordinates forming the path from start to end,
        including both endpoints. Returns None if no path exists.

    Example:
        >>> path = solve_maze(maze.grid, (0, 0), (19, 14))
        >>> if path:
        ...     print(f"Path length: {len(path)} cells")
    """
    # Validate inputs
    height = len(grid)
    if height == 0:
        return None
    width = len(grid[0])

    start_x, start_y = start
    end_x, end_y = end

    # Check bounds
    if not (0 <= start_x < width and 0 <= start_y < height):
        return None
    if not (0 <= end_x < width and 0 <= end_y < height):
        return None

    # BFS setup
    # Queue holds (x, y) coordinates to explore
    queue: deque[Tuple[int, int]] = deque([start])

    # Track visited cells and their predecessors for path reconstruction
    # visited[pos] = predecessor position (or None for start)
    visited: Dict[Tuple[int, int], Optional[Tuple[int, int]]] = {start: None}

    # Direction mappings: direction -> (dx, dy)
    directions = {
        'N': (0, -1),
        'E': (1, 0),
        'S': (0, 1),
        'W': (-1, 0)
    }

    # BFS main loop
    while queue:
        current = queue.popleft()
        cx, cy = current

        # Check if we reached the exit
        if current == end:
            # Reconstruct path by following predecessors backward
            path: List[Tuple[int, int]] = []
            pos: Optional[Tuple[int, int]] = current

            while pos is not None:
                path.append(pos)
                pos = visited[pos]

            # Reverse to get path from start to end
            path.reverse()
            return path

        # Explore neighbors through open walls
        cell = grid[cy][cx]

        for direction, (dx, dy) in directions.items():
            # Check if wall is open in this direction
            if cell.has_wall(direction):
                continue  # Wall blocks this direction

            # Calculate neighbor coordinates
            nx, ny = cx + dx, cy + dy

            # Check bounds
            if not (0 <= nx < width and 0 <= ny < height):
                continue

            neighbor = (nx, ny)

            # Skip if already visited
            if neighbor in visited:
                continue

            # Skip pattern cells (fully enclosed, unreachable)
            if grid[ny][nx].is_pattern:
                continue

            # Mark as visited and add to queue
            visited[neighbor] = current
            queue.append(neighbor)

    # No path found
    return None


def path_to_directions(path: List[Tuple[int, int]]) -> str:
    """
    Convert a path of coordinates to direction letters.

    Args:
        path: List of (x, y) coordinates forming the path.

    Returns:
        String of direction letters (N, E, S, W).
        Empty string if path has less than 2 points.

    Example:
        >>> path = [(0, 0), (1, 0), (1, 1), (1, 2)]
        >>> path_to_directions(path)
        'ESS'
    """
    if len(path) < 2:
        return ""

    directions: List[str] = []

    for i in range(len(path) - 1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]

        dx = x2 - x1
        dy = y2 - y1

        # Determine direction based on delta
        if dx == 1 and dy == 0:
            directions.append('E')
        elif dx == -1 and dy == 0:
            directions.append('W')
        elif dx == 0 and dy == 1:
            directions.append('S')
        elif dx == 0 and dy == -1:
            directions.append('N')
        else:
            # Invalid move (diagonal or too far)
            raise ValueError(
                f"Invalid path segment: ({x1},{y1}) to ({x2},{y2})"
            )

    return ''.join(directions)


def validate_path(
    grid: List[List[Cell]],
    path: List[Tuple[int, int]]
) -> bool:
    """
    Validate that a path is legal (no wall crossings).

    Args:
        grid: 2D list of Cell objects.
        path: List of (x, y) coordinates to validate.

    Returns:
        True if path is valid, False otherwise.
    """
    if len(path) < 2:
        return len(path) == 1

    height = len(grid)
    width = len(grid[0]) if height > 0 else 0

    for i in range(len(path) - 1):
        x1, y1 = path[i]
        x2, y2 = path[i + 1]

        # Check bounds
        if not (0 <= x1 < width and 0 <= y1 < height):
            return False
        if not (0 <= x2 < width and 0 <= y2 < height):
            return False

        # Determine direction
        dx = x2 - x1
        dy = y2 - y1

        # Must be adjacent (not diagonal, not same cell)
        if abs(dx) + abs(dy) != 1:
            return False

        # Check wall in that direction
        cell = grid[y1][x1]

        if dx == 1:  # Moving East
            if cell.has_wall('E'):
                return False
        elif dx == -1:  # Moving West
            if cell.has_wall('W'):
                return False
        elif dy == 1:  # Moving South
            if cell.has_wall('S'):
                return False
        elif dy == -1:  # Moving North
            if cell.has_wall('N'):
                return False

    return True
