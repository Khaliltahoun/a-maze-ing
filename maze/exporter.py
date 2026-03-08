"""
Exporter module - Writes the maze to the output file.

The output file format is specified in the subject:
1. Each cell represented as a hex digit (0-F) encoding walls
2. One row per line
3. Empty line
4. Entry coordinates (x,y)
5. Exit coordinates (x,y)
6. Shortest path as direction letters (N, E, S, W)

Wall encoding (bits):
    Bit 0 (LSB): North wall
    Bit 1: East wall
    Bit 2: South wall
    Bit 3: West wall
    1 = wall closed, 0 = wall open
"""

from pathlib import Path
from typing import Tuple

from mazegen.generator import Maze


class ExportError(Exception):
    """Exception raised for export errors."""
    pass


class MazeExporter:
    """
    Exports a maze to a file in the required format.

    Example:
        >>> exporter = MazeExporter()
        >>> exporter.export(maze, "maze.txt")
    """

    def __init__(self) -> None:
        """Initialize the exporter."""
        pass

    def export(
        self,
        maze: Maze,
        filepath: str,
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int]
    ) -> None:
        """
        Export the maze to a file.

        Args:
            maze: The Maze object to export.
            filepath: Path for the output file.
            entry: Entry coordinates (x, y).
            exit_pos: Exit coordinates (x, y).

        Raises:
            ExportError: If file cannot be written.
        """
        # Find the shortest path
        path = maze.solve(entry, exit_pos)

        if path is None:
            raise ExportError(
                "No path exists between entry and exit - maze is invalid"
            )

        # Convert path to direction string
        directions = self._path_to_directions(path)

        # Build file content
        lines = []

        # Add hex rows
        for row in maze.grid:
            hex_row = ''.join(cell.to_hex() for cell in row)
            lines.append(hex_row)

        # Add empty line
        lines.append('')

        # Add entry coordinates
        lines.append(f"{entry[0]},{entry[1]}")

        # Add exit coordinates
        lines.append(f"{exit_pos[0]},{exit_pos[1]}")

        # Add shortest path
        lines.append(directions)

        # Write to file
        try:
            path_obj = Path(filepath)

            # Create parent directories if needed
            path_obj.parent.mkdir(parents=True, exist_ok=True)

            with open(path_obj, 'w', encoding='utf-8') as f:
                for line in lines:
                    f.write(line + '\n')

        except IOError as e:
            raise ExportError(f"Cannot write output file: {e}")

    def _path_to_directions(self, path: list[Tuple[int, int]]) -> str:
        """
        Convert a path of coordinates to direction letters.

        Args:
            path: List of (x, y) coordinates.

        Returns:
            String of N, E, S, W letters.
        """
        if len(path) < 2:
            return ""

        directions = []

        for i in range(len(path) - 1):
            x1, y1 = path[i]
            x2, y2 = path[i + 1]

            dx = x2 - x1
            dy = y2 - y1

            if dx == 1 and dy == 0:
                directions.append('E')
            elif dx == -1 and dy == 0:
                directions.append('W')
            elif dx == 0 and dy == 1:
                directions.append('S')
            elif dx == 0 and dy == -1:
                directions.append('N')

        return ''.join(directions)

    def to_string(
        self,
        maze: Maze,
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int]
    ) -> str:
        """
        Generate the output file content as a string.

        Useful for testing or display without writing to a file.

        Args:
            maze: The Maze object.
            entry: Entry coordinates.
            exit_pos: Exit coordinates.

        Returns:
            The complete output file content.
        """
        path = maze.solve(entry, exit_pos)

        if path is None:
            return "ERROR: No path exists"

        directions = self._path_to_directions(path)

        lines = []

        for row in maze.grid:
            hex_row = ''.join(cell.to_hex() for cell in row)
            lines.append(hex_row)

        lines.append('')
        lines.append(f"{entry[0]},{entry[1]}")
        lines.append(f"{exit_pos[0]},{exit_pos[1]}")
        lines.append(directions)

        return '\n'.join(lines) + '\n'
