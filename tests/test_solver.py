"""
Tests for the maze solver module.

Tests cover:
- BFS pathfinding
- Path validation
- Direction conversion
- Edge cases
"""

import sys
sys.path.insert(0, 'src')

import pytest
from mazegen import MazeGenerator, Cell
from mazegen.solver import solve_maze, path_to_directions, validate_path


class TestSolver:
    """Tests for the solver module."""

    def test_solve_simple_maze(self) -> None:
        """Test solving a simple maze."""
        generator = MazeGenerator(width=5, height=5, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(4, 4),
            perfect=True
        )

        path = solve_maze(maze.grid, (0, 0), (4, 4))

        assert path is not None
        assert len(path) > 0
        assert path[0] == (0, 0)
        assert path[-1] == (4, 4)

    def test_solve_large_maze(self) -> None:
        """Test solving a larger maze."""
        generator = MazeGenerator(width=20, height=15, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(19, 14),
            perfect=True
        )

        path = solve_maze(maze.grid, (0, 0), (19, 14))

        assert path is not None
        assert path[0] == (0, 0)
        assert path[-1] == (19, 14)

    def test_path_is_valid(self) -> None:
        """Test that found path doesn't cross walls."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        path = solve_maze(maze.grid, (0, 0), (9, 9))
        assert path is not None

        # Verify path validity
        assert validate_path(maze.grid, path)

    def test_path_continuity(self) -> None:
        """Test that path is continuous (adjacent cells)."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        path = solve_maze(maze.grid, (0, 0), (9, 9))
        assert path is not None

        for i in range(len(path) - 1):
            x1, y1 = path[i]
            x2, y2 = path[i + 1]
            # Cells must be adjacent (Manhattan distance = 1)
            assert abs(x2 - x1) + abs(y2 - y1) == 1

    def test_solve_with_different_endpoints(self) -> None:
        """Test solving from various start/end points."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        # Solve from different points
        path1 = solve_maze(maze.grid, (5, 5), (9, 9))
        path2 = solve_maze(maze.grid, (0, 0), (5, 5))
        path3 = solve_maze(maze.grid, (3, 3), (7, 7))

        assert path1 is not None
        assert path2 is not None
        assert path3 is not None


class TestPathToDirections:
    """Tests for path_to_directions function."""

    def test_simple_path(self) -> None:
        """Test converting a simple path."""
        path = [(0, 0), (1, 0), (2, 0)]
        directions = path_to_directions(path)
        assert directions == "EE"

    def test_all_directions(self) -> None:
        """Test all four direction types."""
        # East
        path_e = [(0, 0), (1, 0)]
        assert path_to_directions(path_e) == "E"

        # West
        path_w = [(1, 0), (0, 0)]
        assert path_to_directions(path_w) == "W"

        # South
        path_s = [(0, 0), (0, 1)]
        assert path_to_directions(path_s) == "S"

        # North
        path_n = [(0, 1), (0, 0)]
        assert path_to_directions(path_n) == "N"

    def test_complex_path(self) -> None:
        """Test a path with multiple directions."""
        path = [(0, 0), (1, 0), (1, 1), (1, 2), (2, 2), (2, 1)]
        directions = path_to_directions(path)
        assert directions == "ESSEN"

    def test_empty_path(self) -> None:
        """Test empty path returns empty string."""
        assert path_to_directions([]) == ""

    def test_single_point_path(self) -> None:
        """Test single point path returns empty string."""
        assert path_to_directions([(0, 0)]) == ""

    def test_real_maze_path(self) -> None:
        """Test direction conversion with actual maze path."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        path = solve_maze(maze.grid, (0, 0), (9, 9))
        assert path is not None

        directions = path_to_directions(path)

        # All characters should be valid directions
        assert all(c in 'NESW' for c in directions)

        # Length should be one less than path length
        assert len(directions) == len(path) - 1


class TestValidatePath:
    """Tests for validate_path function."""

    def test_valid_path(self) -> None:
        """Test validating a correct path."""
        generator = MazeGenerator(width=5, height=5, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(4, 4),
            perfect=True
        )

        path = solve_maze(maze.grid, (0, 0), (4, 4))
        assert path is not None
        assert validate_path(maze.grid, path)

    def test_single_cell_path(self) -> None:
        """Test single cell path is valid."""
        generator = MazeGenerator(width=5, height=5, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(4, 4),
            perfect=True
        )

        assert validate_path(maze.grid, [(2, 2)])

    def test_invalid_diagonal_path(self) -> None:
        """Test that diagonal moves are invalid."""
        generator = MazeGenerator(width=5, height=5, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(4, 4),
            perfect=True
        )

        # Create invalid diagonal path
        invalid_path = [(0, 0), (1, 1)]  # Diagonal move
        assert not validate_path(maze.grid, invalid_path)

    def test_out_of_bounds_path(self) -> None:
        """Test that out of bounds path is invalid."""
        generator = MazeGenerator(width=5, height=5, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(4, 4),
            perfect=True
        )

        # Path going out of bounds
        invalid_path = [(4, 4), (5, 4)]
        assert not validate_path(maze.grid, invalid_path)


class TestMazeSolve:
    """Tests for Maze.solve() method."""

    def test_maze_solve_default(self) -> None:
        """Test Maze.solve() with default parameters."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        # Default should use entry and exit
        path = maze.solve()
        assert path is not None
        assert path[0] == maze.entry
        assert path[-1] == maze.exit

    def test_maze_solve_custom_points(self) -> None:
        """Test Maze.solve() with custom start/end."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        path = maze.solve(start=(3, 3), end=(7, 7))
        assert path is not None
        assert path[0] == (3, 3)
        assert path[-1] == (7, 7)

    def test_get_solution_directions(self) -> None:
        """Test Maze.get_solution_directions()."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        directions = maze.get_solution_directions()

        # Should be non-empty string of NESW
        assert len(directions) > 0
        assert all(c in 'NESW' for c in directions)
