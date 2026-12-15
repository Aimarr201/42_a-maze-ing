*This project has been created as part of the 42 curriculum by amendibi, luciamar.*

# A-Maze-Ing

## Descripción

**A-Maze-Ing** es un generador de laberintos escrito en Python, con visualización interactiva en terminal. El proyecto aplica conceptos de teoría de grafos, aleatoriedad reproducible y empaquetado de código reutilizable.

A partir de un fichero de configuración, el programa:

- Genera un laberinto **perfecto**, con un único camino entre cada par de celdas transitables, o un tablero **Pac-Man** con bucles. En este último, el dibujo puede forzar celdas con una sola salida.
- Dibuja el patrón **"42"** con celdas completamente cerradas.
- Calcula el camino más corto de la entrada a la salida.
- Exporta el resultado en un formato hexadecimal validable por herramientas externas.
- Permite interactuar con el laberinto desde el teclado: regenerarlo, mostrar u ocultar la solución, cambiar colores y activar o desactivar la animación.

El motor de generación vive en un paquete independiente, `mazegen`, desacoplado de la interfaz y reutilizable mediante `pip`.

## Instrucciones

### Requisitos previos

- Python 3.10 o superior.
- [`uv`](https://docs.astral.sh/uv/) como gestor de entorno y dependencias.

### Makefile

| Regla | Qué hace |
| --- | --- |
| `make install` | Crea el entorno virtual e instala las dependencias. |
| `make run` | Ejecuta `a_maze_ing.py` con `config.txt`. |
| `make debug` | Ejecuta el programa con el depurador `pdb`. |
| `make build` | Genera los paquetes `mazegen-*.whl` y `mazegen-*.tar.gz` y los copia a la raíz del repositorio. |
| `make test` | Lanza la batería de tests con `pytest`. |
| `make lint` | Ejecuta `flake8` y `mypy` con las opciones del subject. |
| `make lint-strict` | Ejecuta `flake8` y `mypy --strict`. |
| `make clean` | Elimina cachés y artefactos temporales. |
| `make fclean` | Como `clean`, y además elimina el entorno virtual. |
| `make re` | Limpieza completa y ejecución desde cero. |
| `make help` | Muestra el listado de comandos disponibles y su descripción. |

### Ejecución

```zsh
make run
```

### Controles de la interfaz

| Tecla | Acción |
| --- | --- |
| `1` | Generar un laberinto nuevo (la primera vez aparece como *Generate*, después como *New maze*). |
| `2` | Mostrar u ocultar el camino más corto. |
| `3` | Cambiar el color de las paredes. |
| `4` | Cambiar el color del patrón "42". |
| `5` | Cambiar el color del camino. |
| `6` | Activar o desactivar la animación de la generación. |
| `7` | Salir (también `Ctrl+C` y `Ctrl+D`). |


## Formato del archivo de configuración

El fichero `config.txt` contiene una pareja `CLAVE=VALOR` por línea. Las líneas vacías y las que empiezan por `#` se ignoran, así como los comentarios al final de una línea. Las claves no distinguen entre mayúsculas y minúsculas.

| Clave | Obligatoria | Descripción | Ejemplo |
| --- | --- | --- | --- |
| `WIDTH` | Sí | Ancho del laberinto en celdas (entre 5 y 50). | `WIDTH=20` |
| `HEIGHT` | Sí | Alto del laberinto en celdas (entre 5 y 50). | `HEIGHT=15` |
| `ENTRY` | Sí | Coordenadas `x,y` de la entrada. | `ENTRY=0,0` |
| `EXIT` | Sí | Coordenadas `x,y` de la salida. | `EXIT=19,14` |
| `OUTPUT_FILE` | Sí | Fichero de salida (debe terminar en `.txt` y no contener `../`). | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Sí | Modo de generación: `true/1/yes` (perfecto) o `false/0/no` (Pac-Man). | `PERFECT=true` |
| `SEED` | No | Semilla entera para obtener un laberinto reproducible. Si se omite, se elige una al azar. | `SEED=42` |
| `ALGORITHM` | No | Algoritmo de generación: `backtracker` (por defecto) o `prim`. | `ALGORITHM=prim` |


### Formato del archivo de salida

El fichero de salida tiene este formato:

1. Una línea por fila del laberinto, con un dígito hexadecimal por celda.
2. Una línea en blanco.
3. Coordenadas de la entrada (`x,y`).
4. Coordenadas de la salida (`x,y`).
5. Camino más corto usando únicamente las letras `N`, `E`, `S`, `W`.
6. Una línea en blanco y la semilla utilizada para generar ese laberinto, por ejemplo `seed=42`.

Cada dígito codifica las paredes **cerradas** de la celda con estos bits:

| Bit | Valor | Pared |
| --- | --- | --- |
| 0 | 1 | Norte |
| 1 | 2 | Este |
| 2 | 4 | Sur |
| 3 | 8 | Oeste |

Así, `F` es una celda con las cuatro paredes cerradas y `0` es una celda sin paredes.

## Diseño del algoritmo

### Algoritmos de generación

- **Recursive Backtracker**: búsqueda en profundidad implementada de forma **iterativa** con una pila, para evitar límites de recursión. Genera un árbol de expansión con pasillos largos y sinuosos.
- **Prim aleatorizado**: alternativa intercambiable que produce laberintos con más ramificaciones y callejones cortos.



### Algoritmo de resolución

El camino más corto se calcula con **búsqueda en anchura (BFS)**: explora las celdas por distancia creciente desde la entrada, por lo que la primera vez que alcanza la salida lo hace con el menor número de pasos. El camino se reconstruye retrocediendo desde la salida.

## Reusabilidad: paquete `mazegen`

Toda la lógica del generador está en el paquete `mazegen`:

| Módulo | Contenido |
| --- | --- |
| `maze.py` | Modelo `Maze`: cuadrícula de celdas con bits de paredes, vecinos, apertura y cierre de paredes, validación del layout. |
| `generator.py` | Clase `MazeGenerator` y funciones `generate`/`generate_steps`, con los algoritmos *backtracker* y *Prim*, apertura de bucles y limitación de paredes. |
| `pattern.py` | Colocación del patrón "42". |
| `solver.py` | `solve_maze` y `path_to_cells`. |
| `exporter.py` | `export_maze`, que escribe el fichero de salida. |
| `errors.py` | `MazeError`, `GenerationError` y `DataValidationError`. |

### Instalación

El paquete se construye con `make build`. Para instalarlo en cualquier otro proyecto:

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Ejemplo de uso

```python
from mazegen import (
    MazeGenerator,
)

# 1. Instanciar el generador con parámetros propios.
generator = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit=(19, 14),
    output_file="maze.txt",
    perfect=True,
    seed=42,                  # opcional: resultado reproducible
    algorithm="backtracker",  # o "prim"
)

# 2. (Opcional) Colocar el patrón "42" antes de generar.
generator.apply_pattern()

# 3. Generar el laberinto.
generator.generate()

# 4. Obtener la estructura y una solución.
maze = generator.maze
print(maze.cells)             # cells[y][x]: bits de paredes cerradas
print(maze.to_hex_rows())     # filas en hexadecimal
solution = generator.solve()  # por ejemplo "SSEEN..."

# 5. (Opcional) Exportar al formato del subject.
generator.export()
```

Para animar la generación paso a paso se puede iterar sobre `generator.generate_steps()`: el laberinto queda en un estado dibujable tras cada paso.

