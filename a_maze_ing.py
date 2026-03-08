#!/usr/bin/env python3
"""
A-Maze-ing - Maze Generator

This is the main entry point for the maze generation project.
It reads a configuration file, generates a maze, exports it
to a file, and provides an interactive visual display.

Usage:
    python3 a_maze_ing.py config.txt

The configuration file must contain:
    WIDTH, HEIGHT, ENTRY, EXIT, OUTPUT_FILE, PERFECT

Optional:
    SEED (for reproducible generation)

Author: 42 Student
Project: A-Maze-ing (42 School)
"""

import sys
from typing import NoReturn

# Add src to path for mazegen package
sys.path.insert(0, 'src')

from mazegen import MazeGenerator
from mazegen.patterns import can_fit_pattern
from maze.config import ConfigParser, ConfigError, MazeConfig
from maze.exporter import MazeExporter, ExportError
from maze.display import MazeDisplay


def print_error(message: str) -> None:
    """
    Print an error message to stderr.

    Args:
        message: The error message to display.
    """
    print(f"Error: {message}", file=sys.stderr)


def print_warning(message: str) -> None:
    """
    Print a warning message to stderr.

    Args:
        message: The warning message to display.
    """
    print(f"Warning: {message}", file=sys.stderr)


def print_usage() -> None:
    """Print usage information."""
    print("Usage: python3 a_maze_ing.py <config_file>")
    print()
    print("Example:")
    print("    python3 a_maze_ing.py config.txt")
    print()
    print("The configuration file must contain:")
    print("    WIDTH=<number>       Maze width in cells")
    print("    HEIGHT=<number>      Maze height in cells")
    print("    ENTRY=<x>,<y>        Entry coordinates")
    print("    EXIT=<x>,<y>         Exit coordinates")
    print("    OUTPUT_FILE=<path>   Output file path")
    print("    PERFECT=<True/False> Perfect maze flag")
    print()
    print("Optional:")
    print("    SEED=<number>        Random seed for reproducibility")


def create_animation_callback(display: MazeDisplay, config: MazeConfig) -> callable:  # type: ignore
    """Create animation callback for maze generation visualization."""
    from mazegen.cell import Cell

    def callback(
        grid: list,
        x: int,
        y: int,
        action: str
    ) -> None:
        """Render current generation state."""
        # Build temporary maze-like object for display
        class TempMaze:
            def __init__(self) -> None:
                self.width = config.width
                self.height = config.height
                self.grid = grid
                self.pattern_cells: set = set()
                for row in grid:
                    for cell in row:
                        if cell.is_pattern:
                            self.pattern_cells.add((cell.x, cell.y))

        temp = TempMaze()
        print('\033[2J\033[H', end='')  # Clear screen
        print(f"Generating maze using {config.algorithm}...")
        print(f"Action: {action} at ({x}, {y})")
        rendered = display.render(temp, config.entry, config.exit, False)
        print(rendered)

    return callback


def generate_maze(config: MazeConfig, display: MazeDisplay = None) -> tuple:  # type: ignore
    """
    Generate a maze based on the configuration.

    Args:
        config: The parsed MazeConfig object.
        display: Optional display for animation.

    Returns:
        Tuple of (maze, generator) for regeneration support.

    Raises:
        ValueError: If maze generation fails.
    """
    # Check if "42" pattern can fit
    if not can_fit_pattern(config.width, config.height):
        print_warning(
            f"Maze size {config.width}x{config.height} is too small "
            f"for the '42' pattern (minimum 11x9). "
            "Pattern will be omitted."
        )

    # Create generator
    generator = MazeGenerator(
        width=config.width,
        height=config.height,
        seed=config.seed
    )

    # Setup animation if enabled
    anim_callback = None
    if config.animate and display:
        anim_callback = create_animation_callback(display, config)

    # Generate maze
    maze = generator.generate(
        entry=config.entry,
        exit_pos=config.exit,
        perfect=config.perfect,
        algorithm=config.algorithm,
        animate=config.animate,
        animation_callback=anim_callback,
        animation_delay=config.animation_delay
    )

    return maze, generator


def export_maze(maze: object, config: MazeConfig) -> None:
    """
    Export the maze to the output file.

    Args:
        maze: The generated Maze object.
        config: The configuration.

    Raises:
        ExportError: If export fails.
    """
    exporter = MazeExporter()
    exporter.export(
        maze,  # type: ignore
        config.output_file,
        config.entry,
        config.exit
    )
    print(f"Maze exported to: {config.output_file}")


def run_interactive(
    maze: object,
    generator: MazeGenerator,
    config: MazeConfig
) -> None:
    """
    Run the interactive display mode.

    Args:
        maze: The initial Maze object.
        generator: The MazeGenerator for regeneration.
        config: The configuration.
    """
    display = MazeDisplay()

    # Create regeneration callback
    def regenerate() -> object:
        """Regenerate a new maze with random seed."""
        new_generator = MazeGenerator(
            width=config.width,
            height=config.height,
            seed=None  # Random seed for new maze
        )
        new_maze = new_generator.generate(
            entry=config.entry,
            exit_pos=config.exit,
            perfect=config.perfect,
            algorithm=config.algorithm
        )

        # Export the new maze
        exporter = MazeExporter()
        exporter.export(
            new_maze,
            config.output_file,
            config.entry,
            config.exit
        )
        print(f"New maze exported to: {config.output_file}")

        return new_maze

    # Run interactive loop
    display.run_interactive(
        regenerate,
        maze,  # type: ignore
        config.entry,
        config.exit
    )


def main() -> int:
    """
    Main entry point for the maze generator.

    Returns:
        Exit code (0 for success, 1 for error).
    """
    # Check command line arguments
    if len(sys.argv) != 2:
        print_error("Invalid number of arguments")
        print_usage()
        return 1

    # Handle help flag
    if sys.argv[1] in ('-h', '--help'):
        print_usage()
        return 0

    config_file = sys.argv[1]

    # Parse configuration
    try:
        parser = ConfigParser()
        config = parser.parse(config_file)
    except ConfigError as e:
        print_error(str(e))
        return 1

    # Print configuration summary
    print("=" * 40)
    print("A-Maze-ing - Maze Generator")
    print("=" * 40)
    print(f"Size: {config.width}x{config.height}")
    print(f"Entry: {config.entry}")
    print(f"Exit: {config.exit}")
    print(f"Perfect: {config.perfect}")
    print(f"Algorithm: {config.algorithm}")
    print(f"Seed: {config.seed if config.seed else 'random'}")
    print(f"Animate: {config.animate}")
    print(f"Output: {config.output_file}")
    print("=" * 40)
    print()

    # Create display for potential animation
    display = MazeDisplay()

    # Generate maze
    try:
        maze, generator = generate_maze(config, display)
        print("Maze generated successfully!")
    except ValueError as e:
        print_error(f"Failed to generate maze: {e}")
        return 1

    # Export maze
    try:
        export_maze(maze, config)
    except ExportError as e:
        print_error(f"Failed to export maze: {e}")
        return 1

    # Run interactive display
    print()
    print("Starting interactive display...")
    print("(Press Ctrl+C to exit at any time)")
    print()

    try:
        run_interactive(maze, generator, config)
    except KeyboardInterrupt:
        print("\nExiting...")

    return 0


if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        print_error(f"Unexpected error: {e}")
        sys.exit(1)
