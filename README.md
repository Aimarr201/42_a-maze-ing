*This project has been created as part of the 42 curriculum by amendibi, luciamar.*

# A-Maze-Ing

## Descripción

**A-Maze-Ing** es un generador de laberintos escrito en Python, con visualización interactiva en terminal. El proyecto aplica conceptos de teoría de grafos, aleatoriedad reproducible y empaquetado de código reutilizable.

A partir de un fichero de configuración, el programa:

- Genera un laberinto **perfecto** (un único camino entre entrada y salida, sin bucles) o **no perfecto** (modo Pac-Man: conectado, con bucles y sin callejones sin salida).
- Dibuja el patrón **"42"** con celdas completamente cerradas.
- Calcula el camino más corto de la entrada a la salida.
- Exporta el resultado en un formato hexadecimal validable por herramientas externas.
- Permite interactuar con el laberinto desde el teclado: regenerarlo, mostrar u ocultar la solución, cambiar colores y activar o desactivar la animación.

El motor de generación vive en un paquete independiente, `mazegen`, desacoplado de la interfaz y reutilizable mediante `pip`.

## Instrucciones

### Requisitos previos

- Python 3.10 o superior.
- [`uv`](https://docs.astral.sh/uv/) como gestor de entorno y dependencias (usado por el Makefile).
- Dependencia de ejecución: `pydantic`.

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

```bash
python3 a_maze_ing.py config.txt
```

o, con el entorno gestionado por `uv`:

```bash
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

Los colores rotan por una paleta compartida y nunca coinciden entre paredes, patrón y camino. Si la terminal no admite colores (o está definida `NO_COLOR`), el laberinto se dibuja con símbolos: `##` pared, `..` camino, `IN` entrada, `EX` salida y `%%` patrón "42".

Si la entrada estándar no es una terminal (por ejemplo, al usar una tubería), el programa genera el laberinto, escribe el fichero de salida, lo imprime una vez y termina.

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

Ejemplo completo:

```
WIDTH=20 # Maze width
HEIGHT=15 # Maze height
ENTRY=0,0 # Entry coordinates
EXIT=19,14 # Exit coordinates
OUTPUT_FILE=maze.txt # Output filename
PERFECT=True # Is the maze perfect?
ALGORITHM=backtracker # backtracker or prim
```

Las coordenadas deben estar dentro del laberinto y la entrada y la salida deben ser distintas. Ante configuraciones inexistentes, sin permisos, mal formadas o con valores imposibles, el programa finaliza con error e informa del problema por consola.

### Formato del archivo de salida

El fichero de salida tiene este formato:

1. Una línea por fila del laberinto, con un dígito hexadecimal por celda.
2. Una línea en blanco.
3. Coordenadas de la entrada (`x,y`).
4. Coordenadas de la salida (`x,y`).
5. Camino más corto usando únicamente las letras `N`, `E`, `S`, `W`.
6. Una línea en blanco y la semilla utilizada para generar ese laberinto, por ejemplo `seed=42`.

Todas las líneas, incluida la última, terminan con un salto de línea. Cada dígito codifica las paredes **cerradas** de la celda con estos bits:

| Bit | Valor | Pared |
| --- | --- | --- |
| 0 | 1 | Norte |
| 1 | 2 | Este |
| 2 | 4 | Sur |
| 3 | 8 | Oeste |

Así, `F` (15) es una celda con las cuatro paredes cerradas y `0` es una celda sin paredes. Las paredes son coherentes entre celdas vecinas: si una celda tiene pared al Este, su vecina del Este tiene pared al Oeste.

## Diseño del algoritmo

### Algoritmos de generación

- **Recursive Backtracker** (por defecto): búsqueda en profundidad implementada de forma **iterativa** con una pila, para evitar límites de recursión. Genera un árbol de expansión (*spanning tree*) con pasillos largos y sinuosos.
- **Prim aleatorizado** (`ALGORITHM=prim`): alternativa intercambiable que produce laberintos con más ramificaciones y callejones cortos.

Ambos producen laberintos perfectos: grafos conexos y sin ciclos, con un único camino entre dos celdas cualesquiera. Elegimos el *backtracker* como algoritmo principal por ser eficiente, simple de razonar y fácil de ampliar con reglas adicionales para el modo no perfecto.

### Modo no perfecto (`PERFECT=False`)

Sobre el laberinto perfecto se aplican dos fases:

1. **Apertura de bucles:** se abre una fracción de las paredes restantes, evitando crear bloques abiertos de 2x2 para que los pasillos no sean demasiado anchos.
2. **Limitación de paredes:** cada celda debe tener como máximo dos paredes cerradas, de modo que se eliminan los callejones sin salida. Se prefiere abrir paredes que arreglen dos celdas a la vez y que no generen áreas abiertas grandes.

En la validación final del modo no perfecto, se exige al menos dos salidas por celda jugable, con una excepción para celdas forzadas por la vecindad inmediata del patrón "42".

### El patrón "42"

El "42" ocupa un bloque de 7x5 celdas centrado en el laberinto, formado por celdas totalmente cerradas. Antes de generar el laberinto, esas celdas se marcan como bloqueadas y ningún algoritmo las abre. La columna libre entre el 4 y el 2 pasa por el centro del laberinto, por lo que el centro siempre queda transitable.

El patrón **no se aplica** si el laberinto es demasiado pequeño, si la entrada o la salida caen dentro del patrón, o si desconectaría el resto de celdas. En ese caso se informa del problema y el laberinto se genera con normalidad, sin el "42".

### Validación y reproducibilidad

- Tras cada generación se comprueba el laberinto completo: bordes exteriores cerrados, coherencia entre paredes vecinas, ausencia de áreas abiertas de 3x3 o mayores, conectividad total, y número de aristas correcto (árbol en el modo perfecto, al menos dos ciclos independientes en el no perfecto). Si la validación falla, se reintenta hasta un máximo de intentos.
- Con la misma semilla (`SEED`), la misma configuración y el mismo algoritmo se obtiene siempre el mismo laberinto.

### Resolución

El camino más corto se calcula con **búsqueda en anchura (BFS)**: explora las celdas por distancia creciente desde la entrada, por lo que la primera vez que alcanza la salida lo hace con el menor número de pasos. El camino se reconstruye retrocediendo desde la salida.

## Reusabilidad: paquete `mazegen`

Toda la lógica del generador está en el paquete `mazegen`, sin dependencias de la interfaz ni de `a_maze_ing.py`:

| Módulo | Contenido |
| --- | --- |
| `maze.py` | Modelo `Maze` (validado con Pydantic): cuadrícula de celdas con bits de paredes, vecinos, apertura y cierre de paredes, validación del layout. |
| `generator.py` | Clase `MazeGenerator` (interfaz principal instanciable) y funciones `generate`/`generate_steps`, con los algoritmos *backtracker* y *Prim*, apertura de bucles y limitación de paredes. |
| `pattern.py` | Colocación del patrón "42". |
| `solver.py` | `solve_maze` (BFS) y `path_to_cells`. |
| `exporter.py` | `export_maze`, que escribe el fichero de salida. |
| `errors.py` | `MazeError`, `GenerationError` y `DataValidationError`. |

### Instalación

El paquete se construye con `make build`, que deja en la raíz del repositorio los artefactos `mazegen-*.whl` y `mazegen-*.tar.gz`. Para instalarlo en cualquier otro proyecto:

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

## Gestión del equipo y del proyecto

### Roles

- **amendibi:** diseño e implementación del algoritmo de generación (*Recursive Backtracker*), estructura del generador, detección y corrección de bugs y desarrollo de los tests unitarios para garantizar la validez de los laberintos.
- **luciamar:** arquitectura general y flujo de la aplicación, implementación del *solver* (BFS) y toda la parte visual (`display`), incluida la animación paso a paso de la generación.

### Planificación y evolución

- **Análisis inicial:** empezamos con una lectura detallada del subject para entender los objetivos, las restricciones estructurales (patrón "42", ancho máximo de pasillos) y los formatos de salida. En lugar de fijar una planificación rígida, fuimos debatiendo abiertamente cómo encarar la creación, validación y resolución de los laberintos.
- **División orgánica del trabajo:** repartimos las tareas de forma natural según las fortalezas de cada uno en cada momento, manteniendo una comunicación estrecha para que los módulos encajaran entre sí.
- **Flujo de trabajo con Git:** cada miembro trabajó en ramas de funcionalidad independientes. Para integrar cualquier cambio en `main` era obligatorio abrir una *Pull Request* que debía revisar y aceptar el otro miembro del equipo, lo que garantizó un control de calidad cruzado continuo.

### Qué funcionó bien

- **Revisión cruzada en Git:** las ramas independientes y las *Pull Requests* revisadas por la otra persona permitieron detectar fallos de lógica y de estilo antes de llegar a `main`.
- **Separación modular:** desacoplar el paquete `mazegen` de la interfaz y del parser facilitó el desarrollo en paralelo y la escritura de tests sin pisarnos el trabajo.
- **Comunicación y adaptabilidad:** aunque avanzamos sin una hoja de ruta rígida, la comunicación constante hizo que todas las piezas encajaran.

### Qué se podría mejorar

- **Más trabajo presencial conjunto** en el campus, para resolver bloqueos antes y hacer más sesiones de *pair programming* y depuración en directo.
- **Definir antes los contratos entre módulos** (por ejemplo, entre el generador paso a paso y la animación), para evitar ajustes a mitad del proyecto.
- **Tratar antes los casos límite**, como las áreas abiertas superiores a 2x2 y las restricciones del patrón "42", para reducir refactorizaciones posteriores en la apertura de bucles.

### Herramientas utilizadas

- **Desarrollo:** Visual Studio Code, Git y GitHub (ramas y *Pull Requests*), `uv` y Makefile.
- **Calidad:** `flake8`, `mypy` y `pytest`.
- **Comunicación:** Slack para la coordinación diaria, Google para consultar documentación técnica y el aprendizaje entre pares (*peer-to-peer*) con otros estudiantes del campus.

## Recursos y uso de IA

### Referencias

- [Maze Generation: Recursive Backtracking (Aryan Abhishek)](https://aryanab.medium.com/maze-generation-recursive-backtracking-5981bc5cc766)
- [Maze Generation: Recursive Backtracking (Jamis Buck)](https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking)

### Uso de IA

Durante el desarrollo se emplearon herramientas de Inteligencia Artificial de forma complementaria y bajo supervisión:

- **Clarificación de conceptos:** dudas teóricas sobre la gestión de bits en la codificación hexadecimal de las paredes y sobre las restricciones estructurales de los laberintos (perfectos frente a jugables estilo Pac-Man).
- **Estructura y documentación:** apoyo en el diseño de la arquitectura modular del paquete `mazegen`, en la organización del código y en la redacción de la documentación y los *docstrings*.


## Bonus

- **Múltiples algoritmos intercambiables:** el generador soporta `backtracker` y `prim`, seleccionables con la clave `ALGORITHM` del fichero de configuración.
- **Animación de la generación:** la interfaz muestra paso a paso cómo se va construyendo el laberinto y permite activarla o desactivarla con la tecla `6`.
- **Modo trenzado:** en `PERFECT=False` el generador reduce los callejones sin salida y fuerza al menos dos salidas por celda jugable (salvo casos límite junto al patrón "42").
- **Batería de tests:** se han implementado tests automatizados con `pytest` para validar el generador, el solver, el parser de entrada y la visualización.
- **Ayuda del Makefile:** se ha añadido una regla `help` para listar y describir de forma rápida los comandos disponibles del proyecto.
