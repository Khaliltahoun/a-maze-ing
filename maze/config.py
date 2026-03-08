"""
Config module - Parses the maze configuration file.

The configuration file uses KEY=VALUE format with one pair per line.
Lines starting with # are comments and are ignored.

Required keys:
    WIDTH       - Maze width in cells (integer)
    HEIGHT      - Maze height in cells (integer)
    ENTRY       - Entry coordinates as "x,y"
    EXIT        - Exit coordinates as "x,y"
    OUTPUT_FILE - Output filename for the maze
    PERFECT     - Whether maze is perfect ("True" or "False")

Optional keys:
    SEED        - Random seed for reproducibility (integer)
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, Tuple


class ConfigError(Exception):
    """Exception raised for configuration file errors."""
    pass


@dataclass
class MazeConfig:
    """
    Holds the parsed maze configuration.

    All required configuration values are stored here after
    parsing and validation.

    Attributes:
        width: Maze width in cells.
        height: Maze height in cells.
        entry: Entry coordinates (x, y).
        exit: Exit coordinates (x, y).
        output_file: Path for the output file.
        perfect: Whether to generate a perfect maze.
        seed: Random seed (None for random).
        algorithm: Maze generation algorithm.
        animate: Whether to show animation during generation.
        animation_delay: Delay between animation frames.
    """
    width: int
    height: int
    entry: Tuple[int, int]
    exit: Tuple[int, int]
    output_file: str
    perfect: bool
    seed: Optional[int] = None
    algorithm: str = "backtracker"
    animate: bool = False
    animation_delay: float = 0.02


class ConfigParser:
    """
    Parses maze configuration from a text file.

    The parser validates all required keys are present and
    that values are in the correct format.

    Example:
        >>> parser = ConfigParser()
        >>> config = parser.parse("config.txt")
        >>> print(f"Maze size: {config.width}x{config.height}")

    Raises:
        ConfigError: If file is invalid or missing required keys.
    """

    # Required configuration keys
    REQUIRED_KEYS = {'WIDTH', 'HEIGHT', 'ENTRY', 'EXIT', 'OUTPUT_FILE', 'PERFECT'}

    def __init__(self) -> None:
        """Initialize the configuration parser."""
        pass

    def parse(self, filepath: str) -> MazeConfig:
        """
        Parse configuration from a file.

        Args:
            filepath: Path to the configuration file.

        Returns:
            MazeConfig object with parsed values.

        Raises:
            ConfigError: If file cannot be read or is invalid.
        """
        path = Path(filepath)

        if not path.exists():
            raise ConfigError(f"Configuration file not found: {filepath}")

        if not path.is_file():
            raise ConfigError(f"Not a file: {filepath}")

        # Read and parse the file
        try:
            with open(path, 'r', encoding='utf-8') as f:
                content = f.read()
        except IOError as e:
            raise ConfigError(f"Cannot read configuration file: {e}")

        return self._parse_content(content, filepath)

    def _parse_content(self, content: str, filepath: str) -> MazeConfig:
        """
        Parse configuration from file content.

        Args:
            content: The file content as a string.
            filepath: Original filepath (for error messages).

        Returns:
            MazeConfig object.

        Raises:
            ConfigError: If content is invalid.
        """
        config_dict: dict[str, str] = {}
        line_number = 0

        for line in content.splitlines():
            line_number += 1
            line = line.strip()

            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue

            # Parse KEY=VALUE
            if '=' not in line:
                raise ConfigError(
                    f"Invalid syntax at line {line_number}: "
                    f"expected KEY=VALUE format"
                )

            key, _, value = line.partition('=')
            key = key.strip().upper()
            value = value.strip()

            if not key:
                raise ConfigError(
                    f"Empty key at line {line_number}"
                )

            if not value:
                raise ConfigError(
                    f"Empty value for key '{key}' at line {line_number}"
                )

            config_dict[key] = value

        # Validate all required keys are present
        missing_keys = self.REQUIRED_KEYS - set(config_dict.keys())
        if missing_keys:
            raise ConfigError(
                f"Missing required configuration keys: {', '.join(sorted(missing_keys))}"
            )

        # Parse and validate individual values
        return self._build_config(config_dict)

    def _build_config(self, config_dict: dict[str, str]) -> MazeConfig:
        """
        Build MazeConfig from parsed key-value pairs.

        Args:
            config_dict: Dictionary of key-value pairs.

        Returns:
            MazeConfig object.

        Raises:
            ConfigError: If values are invalid.
        """
        # Parse WIDTH
        width = self._parse_int(config_dict['WIDTH'], 'WIDTH')
        if width < 2:
            raise ConfigError("WIDTH must be at least 2")

        # Parse HEIGHT
        height = self._parse_int(config_dict['HEIGHT'], 'HEIGHT')
        if height < 2:
            raise ConfigError("HEIGHT must be at least 2")

        # Parse ENTRY coordinates
        entry = self._parse_coords(config_dict['ENTRY'], 'ENTRY')

        # Parse EXIT coordinates
        exit_pos = self._parse_coords(config_dict['EXIT'], 'EXIT')

        # Validate entry and exit are different
        if entry == exit_pos:
            raise ConfigError("ENTRY and EXIT must be different positions")

        # Validate entry is within bounds
        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ConfigError(
                f"ENTRY {entry} is outside maze bounds ({width}x{height})"
            )

        # Validate exit is within bounds
        if not (0 <= exit_pos[0] < width and 0 <= exit_pos[1] < height):
            raise ConfigError(
                f"EXIT {exit_pos} is outside maze bounds ({width}x{height})"
            )

        # Parse OUTPUT_FILE
        output_file = config_dict['OUTPUT_FILE']
        if not output_file:
            raise ConfigError("OUTPUT_FILE cannot be empty")

        # Parse PERFECT
        perfect = self._parse_bool(config_dict['PERFECT'], 'PERFECT')

        # Parse optional SEED
        seed: Optional[int] = None
        if 'SEED' in config_dict:
            seed = self._parse_int(config_dict['SEED'], 'SEED')

        # Parse optional ALGORITHM
        algorithm = config_dict.get('ALGORITHM', 'backtracker').lower()
        valid_algorithms = ['backtracker', 'prims', 'kruskals']
        if algorithm not in valid_algorithms:
            raise ConfigError(
                f"Invalid ALGORITHM: '{algorithm}'. "
                f"Valid options: {', '.join(valid_algorithms)}"
            )

        # Parse optional ANIMATE
        animate = False
        if 'ANIMATE' in config_dict:
            animate = self._parse_bool(config_dict['ANIMATE'], 'ANIMATE')

        # Parse optional ANIMATION_DELAY
        animation_delay = 0.02
        if 'ANIMATION_DELAY' in config_dict:
            try:
                animation_delay = float(config_dict['ANIMATION_DELAY'])
                if animation_delay < 0:
                    raise ConfigError("ANIMATION_DELAY must be non-negative")
            except ValueError:
                raise ConfigError(
                    f"Invalid ANIMATION_DELAY: '{config_dict['ANIMATION_DELAY']}'"
                )

        return MazeConfig(
            width=width,
            height=height,
            entry=entry,
            exit=exit_pos,
            output_file=output_file,
            perfect=perfect,
            seed=seed,
            algorithm=algorithm,
            animate=animate,
            animation_delay=animation_delay
        )

    def _parse_int(self, value: str, key: str) -> int:
        """Parse an integer value."""
        try:
            return int(value)
        except ValueError:
            raise ConfigError(
                f"Invalid integer for {key}: '{value}'"
            )

    def _parse_coords(self, value: str, key: str) -> Tuple[int, int]:
        """
        Parse coordinates in "x,y" format.

        Args:
            value: String like "0,0" or "19,14".
            key: Key name for error messages.

        Returns:
            Tuple of (x, y) integers.

        Raises:
            ConfigError: If format is invalid.
        """
        if ',' not in value:
            raise ConfigError(
                f"Invalid coordinates for {key}: expected 'x,y' format, got '{value}'"
            )

        parts = value.split(',')
        if len(parts) != 2:
            raise ConfigError(
                f"Invalid coordinates for {key}: expected 'x,y' format, got '{value}'"
            )

        try:
            x = int(parts[0].strip())
            y = int(parts[1].strip())
        except ValueError:
            raise ConfigError(
                f"Invalid coordinates for {key}: not valid integers '{value}'"
            )

        if x < 0 or y < 0:
            raise ConfigError(
                f"Coordinates for {key} must be non-negative: got ({x},{y})"
            )

        return (x, y)

    def _parse_bool(self, value: str, key: str) -> bool:
        """Parse a boolean value (True/False)."""
        lower = value.lower()
        if lower in ('true', '1', 'yes'):
            return True
        if lower in ('false', '0', 'no'):
            return False
        raise ConfigError(
            f"Invalid boolean for {key}: expected True/False, got '{value}'"
        )
