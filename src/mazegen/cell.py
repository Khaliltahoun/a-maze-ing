"""
Cell module - Represents a single cell in the maze.

Each cell has four walls (North, East, South, West) that can be
either present (closed) or absent (open). The walls are stored
as a dictionary with boolean values.

Wall encoding for hexadecimal output:
    Bit 0 (LSB): North wall
    Bit 1: East wall
    Bit 2: South wall
    Bit 3: West wall
"""

from typing import Dict


class Cell:
    """
    Represents a single cell in the maze grid.

    Each cell has coordinates (x, y) and four walls.
    Walls are True if present (closed), False if absent (open).

    Attributes:
        x: The x-coordinate (column) of the cell.
        y: The y-coordinate (row) of the cell.
        walls: Dictionary mapping direction to wall state.
        visited: Whether the cell has been visited during generation.
        is_pattern: Whether this cell is part of the "42" pattern.

    Example:
        >>> cell = Cell(0, 0)
        >>> cell.walls
        {'N': True, 'E': True, 'S': True, 'W': True}
        >>> cell.remove_wall('E')
        >>> cell.walls['E']
        False
    """

    # Direction mappings for wall operations
    # Each direction has an opposite for maintaining wall coherence
    OPPOSITE: Dict[str, str] = {
        'N': 'S',
        'S': 'N',
        'E': 'W',
        'W': 'E'
    }

    # Direction vectors: (dx, dy) for each cardinal direction
    # Used to find neighboring cells
    DIRECTION_VECTORS: Dict[str, tuple[int, int]] = {
        'N': (0, -1),   # North: same column, row above
        'E': (1, 0),    # East: column to the right, same row
        'S': (0, 1),    # South: same column, row below
        'W': (-1, 0)    # West: column to the left, same row
    }

    def __init__(self, x: int, y: int) -> None:
        """
        Initialize a cell with all walls closed.

        Args:
            x: The x-coordinate (column) of the cell.
            y: The y-coordinate (row) of the cell.
        """
        self.x: int = x
        self.y: int = y

        # All walls start as closed (True = wall present)
        self.walls: Dict[str, bool] = {
            'N': True,
            'E': True,
            'S': True,
            'W': True
        }

        # Tracking for maze generation algorithm
        self.visited: bool = False

        # Flag for "42" pattern cells (fully enclosed)
        self.is_pattern: bool = False

    def remove_wall(self, direction: str) -> None:
        """
        Remove a wall in the specified direction.

        Args:
            direction: One of 'N', 'E', 'S', 'W'.

        Raises:
            ValueError: If direction is invalid.
        """
        if direction not in self.walls:
            raise ValueError(f"Invalid direction: {direction}")
        self.walls[direction] = False

    def add_wall(self, direction: str) -> None:
        """
        Add a wall in the specified direction.

        Args:
            direction: One of 'N', 'E', 'S', 'W'.

        Raises:
            ValueError: If direction is invalid.
        """
        if direction not in self.walls:
            raise ValueError(f"Invalid direction: {direction}")
        self.walls[direction] = True

    def has_wall(self, direction: str) -> bool:
        """
        Check if a wall exists in the specified direction.

        Args:
            direction: One of 'N', 'E', 'S', 'W'.

        Returns:
            True if wall exists, False otherwise.

        Raises:
            ValueError: If direction is invalid.
        """
        if direction not in self.walls:
            raise ValueError(f"Invalid direction: {direction}")
        return self.walls[direction]

    def is_fully_enclosed(self) -> bool:
        """
        Check if the cell has all four walls (fully enclosed).

        Returns:
            True if all walls are present, False otherwise.
        """
        return all(self.walls.values())

    def to_hex(self) -> str:
        """
        Convert wall configuration to hexadecimal character.

        The encoding uses bits:
            Bit 0 (LSB): North wall
            Bit 1: East wall
            Bit 2: South wall
            Bit 3: West wall

        A bit is 1 if the wall is closed, 0 if open.

        Returns:
            Single hexadecimal character (0-F).

        Example:
            >>> cell = Cell(0, 0)  # All walls closed
            >>> cell.to_hex()
            'F'
            >>> cell.remove_wall('N')
            >>> cell.remove_wall('E')
            >>> cell.to_hex()
            'C'  # Only S and W walls (binary: 1100)
        """
        value = 0
        if self.walls['N']:
            value |= 1  # Bit 0
        if self.walls['E']:
            value |= 2  # Bit 1
        if self.walls['S']:
            value |= 4  # Bit 2
        if self.walls['W']:
            value |= 8  # Bit 3

        return format(value, 'X')

    @classmethod
    def from_hex(cls, hex_char: str, x: int, y: int) -> 'Cell':
        """
        Create a cell from a hexadecimal character.

        Args:
            hex_char: Single hex character (0-F).
            x: The x-coordinate of the cell.
            y: The y-coordinate of the cell.

        Returns:
            A new Cell with walls set according to hex encoding.

        Raises:
            ValueError: If hex_char is invalid.
        """
        try:
            value = int(hex_char, 16)
        except ValueError:
            raise ValueError(f"Invalid hex character: {hex_char}")

        cell = cls(x, y)
        cell.walls['N'] = bool(value & 1)
        cell.walls['E'] = bool(value & 2)
        cell.walls['S'] = bool(value & 4)
        cell.walls['W'] = bool(value & 8)

        return cell

    def get_neighbor_coords(self, direction: str) -> tuple[int, int]:
        """
        Get the coordinates of the neighboring cell in given direction.

        Args:
            direction: One of 'N', 'E', 'S', 'W'.

        Returns:
            Tuple of (x, y) coordinates for the neighbor.

        Raises:
            ValueError: If direction is invalid.
        """
        if direction not in self.DIRECTION_VECTORS:
            raise ValueError(f"Invalid direction: {direction}")

        dx, dy = self.DIRECTION_VECTORS[direction]
        return (self.x + dx, self.y + dy)

    def __repr__(self) -> str:
        """Return string representation for debugging."""
        walls_str = ''.join(d for d, v in self.walls.items() if v)
        return f"Cell({self.x}, {self.y}, walls={walls_str or 'none'})"

    def __eq__(self, other: object) -> bool:
        """Check equality based on coordinates."""
        if not isinstance(other, Cell):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self) -> int:
        """Hash based on coordinates for use in sets/dicts."""
        return hash((self.x, self.y))
