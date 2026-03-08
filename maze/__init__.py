"""
maze - Application-specific modules for A-Maze-ing.

This package contains modules for:
- Configuration file parsing
- Output file export (hex format)
- Terminal ASCII display

These modules use the reusable mazegen package for core
maze generation and solving functionality.
"""

import sys
from pathlib import Path

# Add src directory to path for mazegen imports
_src_path = str(Path(__file__).parent.parent / 'src')
if _src_path not in sys.path:
    sys.path.insert(0, _src_path)

from maze.config import ConfigParser, MazeConfig
from maze.exporter import MazeExporter
from maze.display import MazeDisplay

__all__ = [
    "ConfigParser",
    "MazeConfig",
    "MazeExporter",
    "MazeDisplay",
]
