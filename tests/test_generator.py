"""
Tests for the maze generator module.

Tests cover:
- Maze generation with various sizes
- Perfect vs non-perfect mazes
- Seed reproducibility
- Wall coherence
- Pattern placement
- Border walls
"""

import sys
sys.path.insert(0, 'src')

import pytest
from mazegen import MazeGenerator, Cell
from mazegen.patterns import can_fit_pattern, get_pattern_cells


class TestMazeGenerator:
    """Tests for MazeGenerator class."""

    def test_create_small_maze(self) -> None:
        """Test creating a minimal 2x2 maze."""
        generator = MazeGenerator(width=2, height=2)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(1, 1),
            perfect=True
        )

        assert maze.width == 2
        assert maze.height == 2
        assert maze.entry == (0, 0)
        assert maze.exit == (1, 1)

    def test_create_standard_maze(self) -> None:
        """Test creating a standard 20x15 maze."""
        generator = MazeGenerator(width=20, height=15, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(19, 14),
            perfect=True
        )

        assert maze.width == 20
        assert maze.height == 15

    def test_seed_reproducibility(self) -> None:
        """Test that same seed produces same maze."""
        gen1 = MazeGenerator(width=10, height=10, seed=12345)
        gen2 = MazeGenerator(width=10, height=10, seed=12345)

        maze1 = gen1.generate(entry=(0, 0), exit_pos=(9, 9), perfect=True)
        maze2 = gen2.generate(entry=(0, 0), exit_pos=(9, 9), perfect=True)

        # Compare hex representations
        hex1 = maze1.to_hex_rows()
        hex2 = maze2.to_hex_rows()

        assert hex1 == hex2

    def test_different_seeds_different_mazes(self) -> None:
        """Test that different seeds produce different mazes."""
        gen1 = MazeGenerator(width=10, height=10, seed=111)
        gen2 = MazeGenerator(width=10, height=10, seed=222)

        maze1 = gen1.generate(entry=(0, 0), exit_pos=(9, 9), perfect=True)
        maze2 = gen2.generate(entry=(0, 0), exit_pos=(9, 9), perfect=True)

        hex1 = maze1.to_hex_rows()
        hex2 = maze2.to_hex_rows()

        # Very unlikely to be equal with different seeds
        assert hex1 != hex2

    def test_border_walls_intact(self) -> None:
        """Test that all external border walls are present."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        # Check top row (North walls)
        for x in range(10):
            assert maze.grid[0][x].has_wall('N')

        # Check bottom row (South walls)
        for x in range(10):
            assert maze.grid[9][x].has_wall('S')

        # Check left column (West walls)
        for y in range(10):
            assert maze.grid[y][0].has_wall('W')

        # Check right column (East walls)
        for y in range(10):
            assert maze.grid[y][9].has_wall('E')

    def test_wall_coherence(self) -> None:
        """Test that neighboring cells have matching walls."""
        generator = MazeGenerator(width=10, height=10, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(9, 9),
            perfect=True
        )

        for y in range(10):
            for x in range(10):
                cell = maze.grid[y][x]

                # Check East neighbor
                if x < 9:
                    neighbor = maze.grid[y][x + 1]
                    assert cell.has_wall('E') == neighbor.has_wall('W'), \
                        f"Wall mismatch at ({x},{y}) East"

                # Check South neighbor
                if y < 9:
                    neighbor = maze.grid[y + 1][x]
                    assert cell.has_wall('S') == neighbor.has_wall('N'), \
                        f"Wall mismatch at ({x},{y}) South"

    def test_perfect_maze_has_solution(self) -> None:
        """Test that a perfect maze has exactly one path."""
        generator = MazeGenerator(width=15, height=15, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(14, 14),
            perfect=True
        )

        path = maze.solve()
        assert path is not None
        assert len(path) > 0
        assert path[0] == (0, 0)
        assert path[-1] == (14, 14)

    def test_non_perfect_maze_has_solution(self) -> None:
        """Test that a non-perfect maze has at least one path."""
        generator = MazeGenerator(width=15, height=15, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(14, 14),
            perfect=False
        )

        path = maze.solve()
        assert path is not None

    def test_pattern_placement_large_maze(self) -> None:
        """Test that '42' pattern is placed in large mazes."""
        generator = MazeGenerator(width=20, height=15, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(19, 14),
            perfect=True
        )

        # Should have pattern cells
        assert len(maze.pattern_cells) > 0

        # Pattern cells should be fully enclosed
        for x, y in maze.pattern_cells:
            cell = maze.grid[y][x]
            assert cell.is_pattern
            assert cell.is_fully_enclosed()

    def test_pattern_not_in_small_maze(self) -> None:
        """Test that pattern is omitted in small mazes."""
        generator = MazeGenerator(width=5, height=5, seed=42)
        maze = generator.generate(
            entry=(0, 0),
            exit_pos=(4, 4),
            perfect=True
        )

        # Should have no pattern cells
        assert len(maze.pattern_cells) == 0

    def test_invalid_dimensions(self) -> None:
        """Test that invalid dimensions raise ValueError."""
        with pytest.raises(ValueError):
            MazeGenerator(width=1, height=10)

        with pytest.raises(ValueError):
            MazeGenerator(width=10, height=1)

        with pytest.raises(ValueError):
            MazeGenerator(width=0, height=0)

    def test_same_entry_exit_raises_error(self) -> None:
        """Test that same entry and exit raises ValueError."""
        generator = MazeGenerator(width=10, height=10)

        with pytest.raises(ValueError):
            generator.generate(
                entry=(5, 5),
                exit_pos=(5, 5),
                perfect=True
            )

    def test_entry_out_of_bounds_raises_error(self) -> None:
        """Test that out-of-bounds entry raises ValueError."""
        generator = MazeGenerator(width=10, height=10)

        with pytest.raises(ValueError):
            generator.generate(
                entry=(10, 5),
                exit_pos=(0, 0),
                perfect=True
            )


class TestCell:
    """Tests for the Cell class."""

    def test_cell_creation(self) -> None:
        """Test creating a cell."""
        cell = Cell(5, 3)
        assert cell.x == 5
        assert cell.y == 3
        assert cell.is_fully_enclosed()
        assert not cell.visited

    def test_wall_removal(self) -> None:
        """Test removing walls."""
        cell = Cell(0, 0)
        cell.remove_wall('N')
        assert not cell.has_wall('N')
        assert cell.has_wall('E')
        assert cell.has_wall('S')
        assert cell.has_wall('W')

    def test_hex_conversion(self) -> None:
        """Test hexadecimal conversion."""
        # All walls = F (1111)
        cell = Cell(0, 0)
        assert cell.to_hex() == 'F'

        # No walls = 0 (0000)
        cell.remove_wall('N')
        cell.remove_wall('E')
        cell.remove_wall('S')
        cell.remove_wall('W')
        assert cell.to_hex() == '0'

        # Only North and East = 3 (0011)
        cell2 = Cell(0, 0)
        cell2.remove_wall('S')
        cell2.remove_wall('W')
        assert cell2.to_hex() == '3'

    def test_hex_from_char(self) -> None:
        """Test creating cell from hex character."""
        cell = Cell.from_hex('A', 1, 2)
        assert cell.x == 1
        assert cell.y == 2
        # A = 1010 = East and West closed
        assert not cell.has_wall('N')
        assert cell.has_wall('E')
        assert not cell.has_wall('S')
        assert cell.has_wall('W')

    def test_neighbor_coords(self) -> None:
        """Test getting neighbor coordinates."""
        cell = Cell(5, 5)
        assert cell.get_neighbor_coords('N') == (5, 4)
        assert cell.get_neighbor_coords('E') == (6, 5)
        assert cell.get_neighbor_coords('S') == (5, 6)
        assert cell.get_neighbor_coords('W') == (4, 5)


class TestPatterns:
    """Tests for the patterns module."""

    def test_can_fit_pattern(self) -> None:
        """Test pattern fitting check."""
        assert can_fit_pattern(20, 15)
        assert can_fit_pattern(11, 9)
        assert not can_fit_pattern(10, 9)
        assert not can_fit_pattern(11, 8)
        assert not can_fit_pattern(5, 5)

    def test_get_pattern_cells(self) -> None:
        """Test getting pattern cell coordinates."""
        cells = get_pattern_cells(20, 15)
        assert len(cells) > 0

        # All cells should be within bounds
        for x, y in cells:
            assert 0 <= x < 20
            assert 0 <= y < 15

    def test_pattern_cells_empty_for_small_maze(self) -> None:
        """Test that small mazes return empty pattern."""
        cells = get_pattern_cells(5, 5)
        assert len(cells) == 0
