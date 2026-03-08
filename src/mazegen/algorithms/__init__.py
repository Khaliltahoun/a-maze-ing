"""
Maze generation algorithms.

Available algorithms:
- backtracker: Recursive Backtracker (DFS) - long corridors
- prims: Prim's algorithm - shorter dead-ends
- kruskals: Kruskal's algorithm - uniform structure
"""

from mazegen.algorithms.backtracker import generate_backtracker
from mazegen.algorithms.prims import generate_prims
from mazegen.algorithms.kruskals import generate_kruskals

ALGORITHMS = {
    'backtracker': generate_backtracker,
    'prims': generate_prims,
    'kruskals': generate_kruskals,
}

__all__ = [
    'ALGORITHMS',
    'generate_backtracker',
    'generate_prims',
    'generate_kruskals',
]
