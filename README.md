*This project has been created as part of the 42 curriculum by amendibi, luciamar.*

# A-Maze-ing

## Description

A-Maze-ing es un generador, visualizador y solucionador de laberintos escrito en
Python. El proyecto genera una cuadrícula conectada a partir de un archivo de
configuración, dibuja el patrón `42`, exporta el laberinto en el formato
hexadecimal pedido por 42 y calcula un camino entre la entrada y la salida.

Los objetivos principales son:

- generar laberintos perfectos (`PERFECT=True`) y laberintos con bucles
  (`PERFECT=False`);
- mantener las restricciones del proyecto: bordes cerrados, paredes simétricas,
  conectividad y ausencia de áreas abiertas demasiado grandes;
- mostrar el resultado en una interfaz de terminal interactiva;
- separar el motor reutilizable `mazegen` de la interfaz y del CLI;
- ofrecer tests, tipado, linting y un paquete distribuible.

## Instructions

### Requisitos

- Python 3.10 o posterior;
- [uv](https://docs.astral.sh/uv/) para crear el entorno y sincronizar las
  dependencias;
- `make` (en Windows se puede usar Git Bash o WSL para ejecutar el Makefile).

### Instalación y comandos del Makefile

Desde la raíz del repositorio:

```bash
make install       # crea .venv y sincroniza dependencias con uv
make run           # instala dependencias y ejecuta el CLI con config.txt
make test          # ejecuta pytest
make lint          # ejecuta flake8 y mypy
make lint-strict   # ejecuta las comprobaciones estrictas
make build         # crea el wheel y el sdist del paquete mazegen
make debug         # ejecuta el programa con pdb
make clean         # elimina artefactos y cachés
make fclean        # clean y eliminación de .venv
```

También se puede ejecutar el programa sin el Makefile:

```bash
uv sync
uv run python a_maze_ing.py config.txt
```

El CLI acepta exactamente un argumento: la ruta del archivo de configuración.
En una terminal interactiva se puede:

| Tecla | Acción |
| --- | --- |
| `1` | Generar o regenerar el laberinto |
| `2` | Mostrar u ocultar el camino de solución |
| `3` | Cambiar el color de las paredes |
| `4` | Cambiar el color del patrón `42` |
| `5` | Cambiar el color del camino |
| `6` | Activar o desactivar la animación |
| `7` | Salir |

En una entrada no interactiva el programa genera, exporta y muestra una única
representación del laberinto, sin esperar teclas.

## Resources & AI Usage

### Referencias

- [Jamis Buck: Maze Generation: Recursive Backtracking](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking)
- [Aryan Agarwal: Maze Generation - Recursive Backtracking](https://aryanab.medium.com/maze-generation-recursive-backtracking-5981bc5cc766)
- Documentación oficial de Python sobre [paquetes](https://docs.python.org/3/tutorial/modules.html#packages),
  [typing](https://docs.python.org/3/library/typing.html) y `random`.
- Documentación de [Pydantic](https://docs.pydantic.dev/) para validación del
  modelo `Maze`.

### Uso de inteligencia artificial

Sí se utilizó Inteligencia Artificial como apoyo, siempre con revisión y
validación humana. En esta actualización se delegó específicamente:

- la auditoría del `README.md` frente a los requisitos del subject y la
  propuesta de una estructura que cubriera todas las secciones obligatorias;
- la comprobación documental de las interfaces ya existentes (`a_maze_ing.py`,
  `mazegen.generator`, `mazegen.exporter`, `display.py` y el Makefile);
- la redacción y mejora de esta documentación.

La IA **no** decide por sí sola el comportamiento del generador ni sustituye
las pruebas. La lógica del generador, el modelo `Maze`, el solver, el parser,
la exportación y la interfaz se mantienen en el código del repositorio y se
validan con tests y revisión del equipo.

## Config File Format

El archivo usa una asignación `KEY=VALUE` por línea. Se ignoran las líneas
vacías y todo lo que aparece después de `#`. Las claves se leen sin distinguir
mayúsculas y minúsculas, aunque se recomienda escribirlas en mayúsculas.

| Clave | Obligatoria | Descripción | Ejemplo |
| --- | --- | --- | --- |
| `WIDTH` | Sí | Ancho en celdas, entre 5 y 50 | `WIDTH=20` |
| `HEIGHT` | Sí | Alto en celdas, entre 5 y 50 | `HEIGHT=15` |
| `ENTRY` | Sí | Coordenadas `x,y` de entrada | `ENTRY=1,1` |
| `EXIT` | Sí | Coordenadas `x,y` de salida | `EXIT=19,14` |
| `OUTPUT_FILE` | Sí | Archivo `.txt` donde se exporta el resultado | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | No | `True`, `1` o `yes` para modo perfecto; cualquier otro valor es no perfecto. Por defecto: `True` | `PERFECT=False` |
| `SEED` | No | Semilla entera para reproducir el laberinto | `SEED=42` |
| `ALGORITHM` | No | Algoritmo de generación: `backtracker` o `prim`. Por defecto: `backtracker` | `ALGORITHM=prim` |

`ENTRY` y `EXIT` deben estar dentro de la cuadrícula y ser diferentes.
`OUTPUT_FILE` debe terminar en `.txt` y no puede usar una ruta de recorrido
hacia el directorio padre (`../`).

Ejemplo:

```text
WIDTH=20
HEIGHT=15
ENTRY=1,1
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
# SEED=42
ALGORITHM=backtracker
```

El archivo exportado contiene una línea hexadecimal por fila, una línea en
blanco, las coordenadas de entrada, las coordenadas de salida y el camino
solución. Cada celda es un dígito hexadecimal cuyos bits representan muros
cerrados: `1=NORTH`, `2=EAST`, `4=SOUTH` y `8=WEST`. La solución utiliza
únicamente `N`, `E`, `S` y `W`.

## Algorithm Design

El paquete ofrece dos algoritmos intercambiables. El predeterminado es un
**iterative recursive backtracker**, es decir, una búsqueda en profundidad
(DFS) implementada con una pila explícita. El generador comienza
con todas las paredes cerradas, parte de `ENTRY`, escoge vecinos no visitados
aleatoriamente y abre la pared en ambos lados. En modo perfecto, el resultado
es un árbol de expansión: todas las celdas jugables están conectadas y existe
un único camino entre dos celdas.

Cuando `PERFECT=False`, después del DFS se abren paredes adicionales para crear
bucles y se aplica una pasada de control para que las celdas jugables no
terminen como callejones sin salida. Cada apertura se comprueba para evitar
áreas abiertas de `2x2` o mayores cuando corresponde. El generador reintenta
la construcción hasta obtener un layout válido.

La segunda estrategia es **randomized Prim**: mantiene una frontera de aristas
entre celdas visitadas y no visitadas, selecciona una arista aleatoria y la
abre cuando incorpora una nueva celda. Ambos métodos producen un árbol de
expansión en modo perfecto y comparten las mismas validaciones y postprocesado
en modo no perfecto.

Se eligió DFS/backtracking porque es sencillo de razonar, eficiente para el
tamaño permitido, produce laberintos conectados de forma natural y permite
emitir eventos incrementales (`generate_steps`) para la animación. Prim aporta
una estructura alternativa con una distribución visual diferente sin duplicar
la interfaz. El solver usa BFS para obtener el camino más corto desde la
entrada hasta la salida.

## Reusability

`mazegen` es un paquete independiente de la interfaz. Se puede construir e
instalar con:

```bash
make build
uv pip install dist/mazegen-1.0.0-py3-none-any.whl
```

También puede instalarse en modo editable desde la raíz:

```bash
uv pip install -e .
```

La API pública se expone desde `mazegen`:

```python
from mazegen import Maze, apply_pattern_42, generate, solve_maze

maze = Maze(
    width=20,
    height=15,
    entry=(1, 1),
    exit=(19, 14),
    output_file="library-maze.txt",
    perfect=False,
    seed=42,
)

pattern = apply_pattern_42(maze.width, maze.height)
if pattern is not None:
    maze.pattern_cells = pattern

generate(maze)
solution = solve_maze(maze)
print(solution)
```

Para integrar una animación, se puede consumir el generador paso a paso:

```python
from mazegen import generate_steps

for step in generate_steps(maze):
    redraw(maze, step)  # la cuadrícula ya incluye el cambio de este paso
```

Además de `Maze`, `generate` y `generate_steps`, el paquete exporta
`solve_maze`, `path_to_cells`, `export_maze`, `apply_pattern_42`, `Step` y las
excepciones públicas.

## Team & Project Management

### Roles

- **amendibi:** diseño e implementación del algoritmo de generación,
  restricciones del layout, depuración y parte de los tests.
- **luciamar:** arquitectura y flujo de la aplicación, parser y CLI,
  solver, exportación, renderizado y animación.
- **Ambos:** diseño de la API de `mazegen`, integración, revisión de código,
  documentación y validación final.

### Planificación frente a la realidad

La planificación inicial separó el proyecto en cuatro bloques: entender el
subject y el formato hexadecimal, implementar el modelo y el generador,
conectar solver/exportador con el CLI y terminar la UI, tests y empaquetado.
En la práctica, el trabajo fue iterativo: las restricciones del patrón `42`,
la conectividad del modo no perfecto y el contrato entre el generador por
pasos y la animación requirieron varias rondas de integración y ajustes.

### Qué funcionó y qué mejorar

Funcionó bien separar `mazegen` de la UI, usar ramas de características y
Pull Requests con revisión cruzada, y mantener tests para el modelo, la
generación, el solver, el input y el display. También fue útil conservar una
`SEED` para reproducir fallos.

Para mejorar, habríamos fijado antes los contratos de la API de generación por
pasos, preparado antes casos límite del patrón `42` y reservado sesiones de
integración conjunta para reducir ajustes al final. Como mejora futura se
podrían añadir algoritmos alternativos seleccionables desde la configuración.

### Herramientas externas

- Git y GitHub: ramas, commits y Pull Requests;
- Visual Studio Code: desarrollo y depuración;
- Makefile y uv: automatización, entorno y empaquetado;
- pytest, flake8 y mypy: tests, estilo y análisis estático;
- Slack y Google: coordinación y consulta de documentación.

## Bonuses

### Braided perfect maze

El modo `PERFECT=False` incluye el paso `_limit_walls`, que abre paredes en
celdas con tres muros cerrados y valida que el layout final no tenga
dead-ends. Para probarlo, cambia `PERFECT=False` y ejecuta:

```bash
uv run python a_maze_ing.py config.txt
```

La salida debe ser un laberinto conectado con **0 dead-ends** según el
analizador del subject, incluido el caso `--max-dead-ends 0`.

### Animación UI

`generate_steps(maze)` produce un evento `Step` por cambio y
`display.animate_generation` redibuja la cuadrícula durante la generación.
En una terminal interactiva, la animación se activa por defecto y se puede
alternar con la tecla `6`.

### Múltiples algoritmos

Implementado. Se puede seleccionar `backtracker` o `prim` en `config.txt`:

```text
ALGORITHM=prim
```

También se puede seleccionar desde Python:

```python
maze = Maze(..., algorithm="prim")
generate(maze)
```
