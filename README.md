*Este proyecto ha sido creado como parte del currículo de 42 amendibi y luciamar*

# A-Maze-Ing

**A-Maze-ing** es un proyecto enfocado en la generación procedural de laberintos y su visualización, aplicando conceptos de teoría de grafos, algoritmos de aleatoriedad y empaquetado de código reutilizable en Python. El objetivo principal es generar laberintos perfectos (con un único camino entre la entrada y la salida) o laberintos jugables (tipo Pac-Man, con bucles y sin pasillos excesivamente amplios) a partir de un archivo de configuración, asegurando restricciones estructurales estrictas y la inclusión del patrón clásico "42".

## Instrucciones y Ejecución
### Requisitos previos
- Python 3.10 o superior.
- Gestor de paquetes (`pip`, `uv`, etc.).

### Uso del Makefile
El proyecto incluye un `Makefile` para automatizar las tareas principales:
- **Instalar dependencias:** `make install`
- **Ejecutar el programa:** `make run` (o directamente `python3 a_maze_ing.py config.txt`)
- **Modo depuración (debug):** `make debug`
- **Limpiar temporales y cachés:** `make clean`
- **Comprobación de estilo (Linting):** `make lint`

## Formato del Archivo de Configuración (`config.txt`)
El archivo de configuración utiliza un formato de una pareja `CLAVE=VALOR` por línea. Las líneas que empiezan por `#` se consideran comentarios y son ignoradas.

| Clave | Descripción | Ejemplo |
| --- | --- | --- |
| `WIDTH` | Ancho del laberinto (número de celdas) | `WIDTH=20` |
| `HEIGHT` | Alto del laberinto | `HEIGHT=15` |
| `ENTRY` | Coordenadas de entrada (x,y) | `ENTRY=0,0` |
| `EXIT` | Coordenadas de salida (x,y) | `EXIT=19,14` |
| `OUTPUT_FILE` | Fichero de salida con el laberinto codificado en hexadecimal | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | Define si el laberinto es perfecto (verdadero/falso) | `PERFECT=True` |

## Elección del Algoritmo de Generación
- **Algoritmo seleccionado:** *Recursive Backtracker* (Búsqueda en profundidad recursiva) asistido con reglas de optimización de bucles y control de áreas abiertas.
- **Justificación:** Se eligió este enfoque porque permite generar de manera eficiente laberintos perfectos mediante árboles de expansión (*spanning trees*), garantizando la conectividad total. Además, facilita el control y la apertura controlada de bucles adicionales cuando el modo `PERFECT=False` está activado, adaptándose perfectamente a los requisitos de tableros jugables.

## Código Reutilizable (Paquete `mazegen`)
Toda la lógica central del generador está encapsulada dentro del paquete independiente `mazegen`, estructurado para ser empaquetado e instalado mediante `pip` (`mazegen-*`) para su reutilización en futuros proyectos. Los componentes principales incluyen:
- `maze.py`: Modelo de datos y validaciones con Pydantic para la matriz de celdas y bits de muros.
- `generator.py`: Motor de generación procedural paso a paso (*backtracker* y gestión de bucles).
- `solver.py`: Algoritmo de resolución por búsqueda en anchura (BFS) para hallar el camino más corto.

Ejemplo básico de uso en Python:
```python
from mazegen.generator import generate
from mazegen.maze import Maze

# Crear y generar un laberinto mediante configuración programática
maze = Maze(width=20, height=15, entry=(0, 0), exit=(19, 14), output_file="maze.txt", perfect=True)
generate(maze)
```

## Gestión del Equipo y del Proyecto
### Roles de cada miembro
    - amendibi
    - luciamar

### Planificación y evolución

### Qué funcionó bien y qué mejorar

### Herramientas específicas utilizadas


## Recursos y Uso de IA


## Características Avanzadas y Bonus
