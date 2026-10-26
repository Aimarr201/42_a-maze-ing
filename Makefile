
VENV = .venv
UV = uv
PYTHON = $(UV) run python
MAIN = a_maze_ing.py
PACKAGE_DIR = mazegen
CONFIG = config.txt


all: help


install:
	@if [ ! -d "$(VENV)" ]; then $(UV) venv $(VENV); fi

	$(UV) pip install flake8 mypy


build: clean
	$(UV) build


run: install
	$(PYTHON) $(MAIN) $(CONFIG)


debug: install
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)


lint: install
	$(UV) run flake8 $(MAIN) $(PACKAGE_DIR)
	$(UV) run mypy --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs $(MAIN) $(PACKAGE_DIR)


lint-strict: install
	$(UV) run flake8 $(MAIN) $(PACKAGE_DIR)
	$(UV) run mypy --strict $(MAIN) $(PACKAGE_DIR)


clean:
	rm -rf __pycache__ $(PACKAGE_DIR)/__pycache__ .mypy_cache dist build *.egg-info
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true


fclean: clean
	rm -rf .venv


re: fclean run


help:
	@echo "Comandos disponibles:"
	@echo "  make install     - Crea venv e instala dependencias"
	@echo "  make run         - Ejecuta el programa"
	@echo "  make debug       - Ejecuta con debugger"
	@echo "  make lint        - Ejecuta flake8 y mypy"
	@echo "  make lint-strict - Ejecuta mypy en modo estricto"
	@echo "  make build       - Genera paquetes"
	@echo "  make clean       - Borra cachés y artefactos"
	@echo "  make fclean      - Borra cachés, artefactos y venv"
	@echo "  make re          - Limpieza total y ejecución"

.PHONY: all install build run debug lint lint-strict clean fclean re help
