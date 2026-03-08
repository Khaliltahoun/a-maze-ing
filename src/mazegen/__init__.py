"""
mazegen - A maze generation library.

Example:
    from mazegen import MazeGenerator

    generator = MazeGenerator(width=20, height=15, seed=42)
    maze = generator.generate(
        entry=(0, 0), exit_pos=(19, 14),
        perfect=True, algorithm='backtracker'
    )
    path = maze.solve()
"""

from mazegen.cell import Cell
from mazegen.maze import Maze
from mazegen.generator import MazeGenerator
from mazegen.solver import solve_maze, path_to_directions
from mazegen.union_find import UnionFind

__all__ = [
    "MazeGenerator",
    "Maze",
    "Cell",
    "UnionFind",
    "solve_maze",
    "path_to_directions",
]

__version__ = "1.0.0"
