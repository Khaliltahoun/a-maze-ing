*This project has been created as part of the 42 curriculum by \<your_login\>.*

# A-Maze-ing

A Python maze generator that creates perfect and non-perfect mazes with visual ASCII display.

## Description

**A-Maze-ing** is a maze generation project that:

- Generates random mazes using the **Recursive Backtracker** algorithm (Depth-First Search)
- Supports **perfect mazes** (exactly one path between any two cells) and **non-perfect mazes** (multiple paths with loops)
- Exports mazes in a hexadecimal wall-encoding format
- Provides an interactive terminal display with color support
- Includes the "42" pattern as a visual marker (if maze is large enough)
- Ensures reproducibility through seed-based random generation

The project consists of two parts:
1. **mazegen** - A reusable Python package for maze generation
2. **a_maze_ing.py** - The main application with configuration and display

## Instructions

### Prerequisites

- Python 3.10 or later
- pip (Python package manager)

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd a-maze-ing

# Install dependencies
make install
```

### Running the Program

```bash
# Using the default configuration
make run

# Using a custom configuration file
make run CONFIG=my_config.txt

# Or directly with Python
python3 a_maze_ing.py config.txt
```

### Debug Mode

```bash
make debug
```

### Running Tests

```bash
make test
```

### Linting

```bash
# Standard lint (flake8 + mypy)
make lint

# Strict lint
make lint-strict
```

### Building the Package

```bash
make build
```

This creates `mazegen-1.0.0-py3-none-any.whl` in the `dist/` directory.

## Configuration File Format

The configuration file uses `KEY=VALUE` format with one pair per line. Lines starting with `#` are comments.

### Required Keys

| Key | Description | Example |
|-----|-------------|---------|
| `WIDTH` | Maze width in cells (≥2) | `WIDTH=20` |
| `HEIGHT` | Maze height in cells (≥2) | `HEIGHT=15` |
| `ENTRY` | Entry coordinates (x,y) | `ENTRY=0,0` |
| `EXIT` | Exit coordinates (x,y) | `EXIT=19,14` |
| `OUTPUT_FILE` | Output filename | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Perfect maze flag | `PERFECT=True` |

### Optional Keys

| Key | Description | Example |
|-----|-------------|---------|
| `SEED` | Random seed for reproducibility | `SEED=42` |

### Example Configuration

```ini
# Maze Generation Configuration
WIDTH=20
HEIGHT=15
ENTRY=0,0
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
SEED=42
```

## Maze Generation Algorithm

### Algorithm: Recursive Backtracker (Depth-First Search)

The maze is generated using the **Recursive Backtracker** algorithm, which is a randomized depth-first search approach.

#### How It Works

1. **Start** at a random cell and mark it as visited
2. **While** there are unvisited cells:
   - If current cell has unvisited neighbors:
     - **Choose** a random unvisited neighbor
     - **Remove** the wall between current and chosen cell
     - **Move** to the chosen cell and mark it visited
   - Else:
     - **Backtrack** to the previous cell

This creates a **spanning tree** of the grid graph, resulting in a **perfect maze** where there is exactly one path between any two cells.

#### Why This Algorithm?

1. **Simplicity**: Easy to understand and implement
2. **Quality**: Produces long, winding corridors (good for maze aesthetics)
3. **Perfect Mazes**: Guarantees a unique solution path
4. **Memory Efficient**: Uses iterative DFS with explicit stack (avoids Python recursion limits)
5. **Bias**: Creates mazes with a river-like texture, which is visually appealing

#### Time & Space Complexity

- **Time Complexity**: O(W × H) where W = width, H = height
- **Space Complexity**: O(W × H) for the grid + O(W × H) for the stack in worst case

### Wall Encoding

Each cell is encoded as a hexadecimal digit (0-F) representing its walls:

| Bit | Direction |
|-----|-----------|
| 0 (LSB) | North |
| 1 | East |
| 2 | South |
| 3 | West |

- `1` = wall present (closed)
- `0` = wall absent (open)

Examples:
- `F` (1111) = all walls closed
- `0` (0000) = all walls open
- `3` (0011) = only North and East walls
- `A` (1010) = East and West walls

### Pathfinding: Breadth-First Search (BFS)

The shortest path is found using **BFS**, which guarantees the optimal path in an unweighted graph.

## Reusable Code: mazegen Package

The `mazegen` package can be installed separately and used in other projects.

### Installation

```bash
pip install dist/mazegen-1.0.0-py3-none-any.whl
```

### Usage Example

```python
from mazegen import MazeGenerator

# Create a generator with specific dimensions and seed
generator = MazeGenerator(width=20, height=15, seed=42)

# Generate a perfect maze
maze = generator.generate(
    entry=(0, 0),
    exit_pos=(19, 14),
    perfect=True
)

# Access the grid
grid = maze.grid  # 2D list of Cell objects

# Access a specific cell
cell = maze.get_cell(5, 3)
print(cell.walls)  # {'N': True, 'E': False, 'S': False, 'W': True}

# Find the shortest path
path = maze.solve()  # Returns list of (x, y) coordinates

# Get path as directions
directions = maze.get_solution_directions()  # Returns "ESSSWW..."

# Export to hex format
hex_rows = maze.to_hex_rows()  # List of hex strings, one per row
```

### API Reference

#### `MazeGenerator(width, height, seed=None)`

Creates a maze generator.

- `width`: Maze width in cells (≥2)
- `height`: Maze height in cells (≥2)
- `seed`: Random seed for reproducibility (optional)

#### `MazeGenerator.generate(entry, exit_pos, perfect=True)`

Generates a maze.

- `entry`: Entry coordinates (x, y)
- `exit_pos`: Exit coordinates (x, y)
- `perfect`: If True, creates perfect maze; if False, adds loops

Returns a `Maze` object.

#### `Maze.solve(start=None, end=None)`

Finds shortest path using BFS.

- `start`: Start position (defaults to entry)
- `end`: End position (defaults to exit)

Returns list of (x, y) coordinates or None if no path.

## Interactive Display

The terminal display provides:

1. **Re-generate a new maze** - Creates a new random maze
2. **Show/Hide path** - Toggle solution path display
3. **Change colors** - Cycle through wall color schemes
4. **Quit** - Exit the application

### Display Characters

- `█` - Wall
- `E` - Entry point (magenta background)
- `X` - Exit point (red background)
- `*` - Solution path (blue background)
- `▓` - "42" pattern cells (yellow)

## Project Structure

```
a-maze-ing/
├── a_maze_ing.py          # Main entry point
├── Makefile               # Build automation
├── config.txt             # Default configuration
├── README.md              # This file
├── pyproject.toml         # Package configuration
├── .gitignore
│
├── src/
│   └── mazegen/           # Reusable package
│       ├── __init__.py
│       ├── generator.py   # MazeGenerator class
│       ├── cell.py        # Cell data structure
│       ├── solver.py      # BFS pathfinding
│       └── patterns.py    # "42" pattern
│
├── maze/                  # Application modules
│   ├── __init__.py
│   ├── config.py          # Configuration parser
│   ├── exporter.py        # Output file writer
│   └── display.py         # Terminal renderer
│
└── tests/                 # Unit tests
    ├── __init__.py
    ├── test_generator.py
    ├── test_config.py
    └── test_solver.py
```

## Resources

### References

- [Maze Generation Algorithms](https://en.wikipedia.org/wiki/Maze_generation_algorithm)
- [Recursive Backtracker](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking)
- [Graph Theory - Spanning Trees](https://en.wikipedia.org/wiki/Spanning_tree)
- [BFS Pathfinding](https://en.wikipedia.org/wiki/Breadth-first_search)
- [Python Type Hints (PEP 484)](https://peps.python.org/pep-0484/)
- [Python Docstrings (PEP 257)](https://peps.python.org/pep-0257/)

### AI Usage

AI tools were used in this project for:
- Code structure planning and organization
- Docstring generation following PEP 257
- Test case design and coverage analysis
- README documentation writing

All AI-generated content was reviewed, tested, and validated manually.

## Team & Project Management

### Team Roles

- **Developer**: Implementation of all modules
- **Reviewer**: Code quality and testing

### Planning Evolution

1. **Initial Phase**: Subject analysis, algorithm selection
2. **Core Development**: mazegen package implementation
3. **Application Layer**: Config parser, exporter, display
4. **Testing & Polish**: Unit tests, linting, documentation

### What Worked Well

- Modular architecture allowed independent testing
- Recursive Backtracker produced high-quality mazes
- Type hints caught potential bugs early

### Areas for Improvement

- Could add more maze generation algorithms (Prim's, Kruskal's)
- Animation during generation would be a nice bonus
- MLX graphical display as alternative to terminal

### Tools Used

- **Python 3.10+**: Core language
- **pytest**: Unit testing
- **flake8**: Code style
- **mypy**: Static type checking
- **build**: Package building

## License

This project is part of the 42 School curriculum.
