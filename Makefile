# A-Maze-ing Makefile
# Automates common development tasks

.PHONY: install run debug clean lint lint-strict test build help

# Default configuration file
CONFIG ?= config.txt

# Python interpreter
PYTHON = python3

help:
	@echo "A-Maze-ing - Maze Generator"
	@echo ""
	@echo "Usage:"
	@echo "  make install      Install project dependencies"
	@echo "  make run          Run the maze generator with default config"
	@echo "  make run CONFIG=<file>  Run with custom config file"
	@echo "  make debug        Run in debug mode with pdb"
	@echo "  make clean        Remove temporary files and caches"
	@echo "  make lint         Run flake8 and mypy linters"
	@echo "  make lint-strict  Run linters with strict mypy settings"
	@echo "  make test         Run unit tests"
	@echo "  make build        Build the mazegen package"
	@echo ""

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install flake8 mypy pytest build
	$(PYTHON) -m pip install -e .

run:
	$(PYTHON) a_maze_ing.py $(CONFIG)

debug:
	$(PYTHON) -m pdb a_maze_ing.py $(CONFIG)

clean:
	@echo "Cleaning temporary files..."
	rm -rf __pycache__
	rm -rf .mypy_cache
	rm -rf .pytest_cache
	rm -rf src/mazegen/__pycache__
	rm -rf maze/__pycache__
	rm -rf tests/__pycache__
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info
	rm -rf src/*.egg-info
	rm -rf src/mazegen.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@echo "Clean complete."

lint:
	@echo "Running flake8..."
	flake8 .
	@echo "Running mypy..."
	mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs
	@echo "Lint complete."

lint-strict:
	@echo "Running flake8..."
	flake8 .
	@echo "Running mypy with strict settings..."
	mypy . --strict
	@echo "Strict lint complete."

test:
	$(PYTHON) -m pytest tests/ -v

build:
	@echo "Building mazegen package..."
	$(PYTHON) -m build
	@echo "Package built. Check dist/ directory."
