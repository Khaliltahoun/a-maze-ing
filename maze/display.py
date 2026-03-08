"""
Display module - Terminal ASCII rendering of the maze.

Provides visual representation of the maze with:
- Walls shown as block characters
- Entry and exit markers
- Solution path display
- Color support using ANSI escape codes

User interactions:
1. Re-generate a new maze
2. Show/Hide the shortest path
3. Change wall colors
4. Quit the application
"""

import sys
from typing import List, Optional, Set, Tuple

from mazegen.generator import Maze


class Colors:
    """
    ANSI color codes for terminal output.

    These codes work in most modern terminals.
    """
    # Reset
    RESET = '\033[0m'

    # Regular colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'

    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'

    # Bold/Bright
    BOLD = '\033[1m'

    # Available wall color options
    WALL_COLORS = [
        ('White', WHITE + BG_WHITE),
        ('Blue', BLUE + BG_BLUE),
        ('Green', GREEN + BG_GREEN),
        ('Red', RED + BG_RED),
        ('Yellow', YELLOW + BG_YELLOW),
        ('Cyan', CYAN + BG_CYAN),
        ('Magenta', MAGENTA + BG_MAGENTA),
    ]


class MazeDisplay:
    """
    Handles terminal display and user interaction for the maze.

    The display uses Unicode block characters to draw walls and
    ANSI escape codes for colors.

    Cell rendering (2 chars wide, 1 char tall per cell):
    - Full block for walls
    - Space for passages
    - Special markers for entry (E), exit (X), and path (*)

    Example:
        >>> display = MazeDisplay()
        >>> display.run(maze, config)
    """

    # Characters for display
    WALL = '\u2588'      # Full block (█)
    PASSAGE = ' '        # Empty space
    ENTRY = 'E'          # Entry marker
    EXIT = 'X'           # Exit marker
    PATH = '*'           # Solution path
    PATTERN = '\u2593'   # Dark shade for "42" pattern (▓)

    def __init__(self) -> None:
        """Initialize the display."""
        self.wall_color_index = 0
        self.show_path = False
        self.current_maze: Optional[Maze] = None
        self.entry: Tuple[int, int] = (0, 0)
        self.exit_pos: Tuple[int, int] = (0, 0)

    def render(
        self,
        maze: Maze,
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int],
        show_path: bool = False
    ) -> str:
        """
        Render the maze as an ASCII string with colors.

        Each cell is rendered as a 2-wide x 1-tall area, with walls
        drawn between cells. The total output is:
        - Width: (maze.width * 2) + 1 characters
        - Height: (maze.height * 2) + 1 characters

        Args:
            maze: The Maze object to render.
            entry: Entry coordinates.
            exit_pos: Exit coordinates.
            show_path: Whether to show the solution path.

        Returns:
            Multi-line string of the rendered maze.
        """
        width = maze.width
        height = maze.height
        grid = maze.grid

        # Get path cells if showing path
        path_cells: Set[Tuple[int, int]] = set()
        if show_path:
            path = maze.solve(entry, exit_pos)
            if path:
                path_cells = set(path)

        # Get current wall color
        _, wall_color = Colors.WALL_COLORS[self.wall_color_index]

        # Build the display grid (2*width+1) x (2*height+1)
        # Each cell takes 2x2 space: the cell itself and its S/E walls
        display_height = height * 2 + 1
        display_width = width * 2 + 1

        # Initialize display buffer with spaces
        buffer: List[List[str]] = [
            [' ' for _ in range(display_width)]
            for _ in range(display_height)
        ]

        # Draw corners (always walls)
        for dy in range(display_height):
            for dx in range(display_width):
                if dy % 2 == 0 and dx % 2 == 0:
                    # Corner position - always a wall
                    buffer[dy][dx] = self.WALL

        # Draw horizontal walls (North/South)
        for y in range(height):
            for x in range(width):
                cell = grid[y][x]
                display_y = y * 2
                display_x = x * 2 + 1

                # North wall of this cell
                if cell.has_wall('N'):
                    buffer[display_y][display_x] = self.WALL

        # Draw last row South walls
        for x in range(width):
            cell = grid[height - 1][x]
            display_y = height * 2
            display_x = x * 2 + 1
            if cell.has_wall('S'):
                buffer[display_y][display_x] = self.WALL

        # Draw vertical walls (West/East)
        for y in range(height):
            for x in range(width):
                cell = grid[y][x]
                display_y = y * 2 + 1
                display_x = x * 2

                # West wall of this cell
                if cell.has_wall('W'):
                    buffer[display_y][display_x] = self.WALL

        # Draw last column East walls
        for y in range(height):
            cell = grid[y][width - 1]
            display_y = y * 2 + 1
            display_x = width * 2
            if cell.has_wall('E'):
                buffer[display_y][display_x] = self.WALL

        # Draw cell contents (center of each cell)
        for y in range(height):
            for x in range(width):
                cell = grid[y][x]
                display_y = y * 2 + 1
                display_x = x * 2 + 1

                if (x, y) == entry:
                    buffer[display_y][display_x] = self.ENTRY
                elif (x, y) == exit_pos:
                    buffer[display_y][display_x] = self.EXIT
                elif cell.is_pattern:
                    buffer[display_y][display_x] = self.PATTERN
                elif (x, y) in path_cells:
                    buffer[display_y][display_x] = self.PATH
                else:
                    buffer[display_y][display_x] = self.PASSAGE

        # Convert buffer to colored string
        lines = []
        for row in buffer:
            line_parts = []
            for char in row:
                if char == self.WALL:
                    line_parts.append(f"{wall_color}{self.WALL}{Colors.RESET}")
                elif char == self.ENTRY:
                    line_parts.append(
                        f"{Colors.BG_MAGENTA}{Colors.WHITE}{self.ENTRY}"
                        f"{Colors.RESET}"
                    )
                elif char == self.EXIT:
                    line_parts.append(
                        f"{Colors.BG_RED}{Colors.WHITE}{self.EXIT}"
                        f"{Colors.RESET}"
                    )
                elif char == self.PATH:
                    line_parts.append(
                        f"{Colors.BG_BLUE}{Colors.WHITE}{self.PATH}"
                        f"{Colors.RESET}"
                    )
                elif char == self.PATTERN:
                    line_parts.append(
                        f"{Colors.YELLOW}{self.PATTERN}{Colors.RESET}"
                    )
                else:
                    line_parts.append(char)
            lines.append(''.join(line_parts))

        return '\n'.join(lines)

    def display(
        self,
        maze: Maze,
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int]
    ) -> None:
        """
        Display the maze and show the interactive menu.

        Args:
            maze: The Maze object to display.
            entry: Entry coordinates.
            exit_pos: Exit coordinates.
        """
        self.current_maze = maze
        self.entry = entry
        self.exit_pos = exit_pos

        # Clear screen
        print('\033[2J\033[H', end='')

        # Render and print maze
        rendered = self.render(maze, entry, exit_pos, self.show_path)
        print(rendered)

        # Print menu
        print()
        self._print_menu()

    def _print_menu(self) -> None:
        """Print the interactive menu."""
        path_status = "Hide" if self.show_path else "Show"
        color_name, _ = Colors.WALL_COLORS[self.wall_color_index]

        print(f"{Colors.BOLD}=== A-Maze-ing ==={Colors.RESET}")
        print("1. Re-generate a new maze")
        print(f"2. {path_status} path from entry to exit")
        print(f"3. Rotate maze colors (current: {color_name})")
        print("4. Quit")

    def run_interactive(
        self,
        generator_callback: callable,  # type: ignore
        initial_maze: Maze,
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int]
    ) -> None:
        """
        Run the interactive display loop.

        Args:
            generator_callback: Function to call to regenerate maze.
            initial_maze: The initial maze to display.
            entry: Entry coordinates.
            exit_pos: Exit coordinates.
        """
        self.current_maze = initial_maze

        while True:
            # Display current state
            self.display(self.current_maze, entry, exit_pos)

            # Get user input
            try:
                choice = input(f"Choice? (1-4): ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nExiting...")
                break

            if choice == '1':
                # Regenerate maze
                try:
                    self.current_maze = generator_callback()
                    self.show_path = False
                    print("New maze generated!")
                except Exception as e:
                    print(f"Error generating maze: {e}")
                    input("Press Enter to continue...")

            elif choice == '2':
                # Toggle path display
                self.show_path = not self.show_path

            elif choice == '3':
                # Rotate wall color
                self.wall_color_index = (
                    (self.wall_color_index + 1) % len(Colors.WALL_COLORS)
                )

            elif choice == '4':
                print("Goodbye!")
                break

            else:
                print("Invalid choice. Please enter 1-4.")
                input("Press Enter to continue...")

    def print_static(
        self,
        maze: Maze,
        entry: Tuple[int, int],
        exit_pos: Tuple[int, int],
        show_path: bool = False
    ) -> None:
        """
        Print the maze once without interactive mode.

        Useful for non-interactive execution or testing.

        Args:
            maze: The Maze object to display.
            entry: Entry coordinates.
            exit_pos: Exit coordinates.
            show_path: Whether to show the solution path.
        """
        rendered = self.render(maze, entry, exit_pos, show_path)
        print(rendered)


def clear_screen() -> None:
    """Clear the terminal screen."""
    print('\033[2J\033[H', end='')
    sys.stdout.flush()
