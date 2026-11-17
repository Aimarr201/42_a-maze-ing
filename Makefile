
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
	@echo "Comandos disponibles:"
	@echo "  make run         - Ejecuta el programa"
	@echo "  make install     - Crea venv e instala dependencias"
	@echo "  make build       - Genera los paquetes .whl/.tar.gz"
	@echo "  make debug       - Ejecuta con debugger"
	@echo "  make test        - Ejecuta los tests"
	@echo "  make lint        - Pasa flake8 y mypy"
	@echo "  make lint-strict - Pasa flake8 y mypy en modo --strict"
	@echo "  make clean       - Elimina cachés"
	@echo "  make fclean      - Elimina cachés y el entorno virtual"
	@echo "  make re          - Limpieza total y ejecución desde cero"

.PHONY: all install build run debug test lint lint-strict clean fclean re help
