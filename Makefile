
UV = uv
PYTHON = $(UV) run python
MAIN = a_maze_ing.py
CONFIG = config.txt
FILES = $(shell git ls-files -co --exclude-standard '*.py')


all: help


install:
	$(UV) sync

build: clean
	$(UV) build
	@cp dist/* . 2>/dev/null || true

run: install
	$(PYTHON) $(MAIN) $(CONFIG)


debug: install
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)


lint: install
	$(UV) run flake8 $(FILES)
	$(UV) run mypy $(FILES) --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs


lint-strict: install
	$(UV) run flake8 $(FILES)
	$(UV) run mypy $(FILES) --strict


test: install
	$(UV) run pytest tests


clean:
	rm -rf __pycache__ .mypy_cache .pytest_cache dist build *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true


fclean: clean
	rm -rf .venv


re: fclean run


help:
	@echo "Available commands:"
	@echo "  make run         - Runs the program"
	@echo "  make install     - Creates venv and installs dependencies"
	@echo "  make build       - Generates .whl/.tar.gz packages"
	@echo "  make debug       - Runs with debugger"
	@echo "  make test        - Runs the tests"
	@echo "  make lint        - Runs flake8 and mypy"
	@echo "  make lint-strict - Runs flake8 and mypy in --strict mode"
	@echo "  make clean       - Removes caches"
	@echo "  make fclean      - Removes caches and the virtual environment"
	@echo "  make re          - Full clean and run from scratch"

.PHONY: all install build run debug test lint lint-strict clean fclean re help
