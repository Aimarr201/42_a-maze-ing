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
- **amendibi:** Encargado del diseño e implementación del algoritmo de generación de laberintos (*Recursive Backtracker*), la estructura del generador, la detección y resolución de bugs, y el desarrollo de la batería de pruebas unitarias (tests) para garantizar la estabilidad y validez de los tableros.
- **luciamar:** Encargada del desarrollo general de la arquitectura y flujo de la aplicación, la implementación del sistema de resolución (*solver* con BFS y A\*), y toda la parte visual (*display*) incluyendo las animaciones paso a paso de generación y resolución del laberinto..

### Planificación y evolución

 - **Fase inicial de análisis y diseño conceptual:** El proyecto comenzó con una lectura comprensiva y detallada de todo el subject para entender los objetivos principales, las restricciones estructurales (como el patrón "42" y los límites de los pasillos) y los formatos de salida. En lugar de realizar una planificación rígida desde el primer minuto, fuimos analizando y debatiendo de forma abierta sobre cómo encarar la creación, validación y resolución de los laberintos según intuíamos que mejor encajaba.

 - **División orgánica del trabajo:** A medida que avanzábamos, nos íbamos dividiendo las tareas de manera natural "según lo que nos pedía el cuerpo" y las fortalezas del momento, asegurando en todo momento una estrecha comunicación para mantener la coherencia y la integración fluida entre los módulos desarrollados por cada uno.

- **Flujo de trabajo y control de versiones (Git):**  El desarrollo técnico se estructuró profesionalmente mediante Git. Cada miembro trabajó en ramas de características independientes (feature branches). Para integrar cualquier cambio a la rama principal (main), era obligatorio abrir una Pull Request (PR) que debía ser revisada, validada y aceptada exclusivamente por el otro miembro del equipo, garantizando así un control de calidad cruzado continuo.


### Qué funcionó bien y qué mejorar
- **Qué funcionó bien:**
  - **Flujo de trabajo en Git y revisión cruzada:** El sistema de ramas independientes y *Pull Requests* obligatorias revisadas por el otro miembro permitió detectar fallos de lógica y estilo antes de llegar a `main`, manteniendo el código limpio y estable en todo momento.
  - **Separación modular del proyecto:** Desacoplar el paquete reutilizable `mazegen` de la interfaz visual y el parser facilitó enormemente el desarrollo paralelo y la escritura de tests unitarios sin pisarnos el trabajo.
  - **Comunicación y adaptabilidad:** A pesar de avanzar de forma orgánica sin una hoja de ruta rígida, mantuvimos una comunicación constante para asegurar que todas las piezas encajaran con coherencia.

- **Qué se podría mejorar:**
  - **Mayor presencia física conjunta:** Coincidir más físicamente en el campus durante el desarrollo habría agilizado la resolución de bloqueos puntuales, la integración de la parte visual con el motor de generación y las sesiones de *pair programming* o depuración en directo.
  - **Definición temprana de contratos e interfaces:** Acordar desde el primer día los formatos exactos de retorno entre módulos (por ejemplo, entre el generador paso a paso y el *display* animado) habría evitado tener que hacer pequeños ajustes de adaptación a mitad del proyecto.
  - **Gestión de casos límite desde el inicio:** Incorporar antes las validaciones para evitar áreas abiertas superiores a 2x2 y las restricciones del patrón "42" habría reducido las refactorizaciones posteriores en el algoritmo de apertura de bucles.

### Herramientas específicas utilizadas
- **Entorno y desarrollo:** Visual Studio Code (VSC), GitHub (control de versiones, ramas de características y revisión cruzada mediante *Pull Requests*) y Makefile.
  - **Comunicación y apoyo:** Slack para la coordinación diaria, Google para documentación técnica y consulta de referencias, y **el poder de la comunicación directa y el aprendizaje entre pares (*peer-to-peer*)**, preguntando y debatiendo siempre que fue posible con otros estudiantes del campus para contrastar ideas y resolver bloqueos.

## Recursos y Uso de IA

**Algoritmos**

- https://aryanab.medium.com/maze-generation-recursive-backtracking-5981bc5cc766
- https://weblog.jamisbuck.org/2010/12/27/maze-generation-recursive-backtracking

**Uso de IA**.

Durante el desarrollo del proyecto, se emplearon herramientas de Inteligencia Artificial de forma complementaria y bajo estricta supervisión para optimizar el flujo de trabajo:

- **Clarificación de ideas y conceptos:** Resolución de dudas teóricas sobre la gestión de bits en la codificación hexadecimal de muros y la validación de restricciones estructurales (perfect mazes frente a tableros jugables estilo Pac-Man).

- **Estructuración y documentación:** Apoyo en el diseño de la arquitectura modular del paquete mazegen, organización lógica del código y redacción técnica de la documentación y los comentarios (docstrings siguiendo estándares PEP 257).


## Características Avanzadas y Bonus

### 1. Tablero Trenzado (Braided Maze) sin Callejones sin Salida

- **Descripción:** Implementación avanzada para el modo no perfecto (PERFECT=False), permitiendo generar laberintos completamente trenzados donde se eliminan por completo los callejones sin salida (dead-ends = 0), tal como contempla la opcionalidad del subject.
- **Utilidad:** Diseñado específicamente para ofrecer una experiencia de juego fluida tipo Pac-Man, garantizando que un jugador perseguido jamás quede atrapado en una vía muerta sin escapatoria y validado mediante el analizador oficial con --max-dead-ends 0.


### 2. Visualización Interactiva y Animaciones en Tiempo Real
- **Descripción:** Gracias a los módulos display.py y menu.py, la aplicación ofrece una interfaz visual interactiva (tanto en formato ASCII para terminal como mediante MiniLibX) que permite animar paso a paso la generación del laberinto y el trazado de la solución con BFS/A*.
- **Utilidad:** Ofrece interactividad en tiempo real para regenerar tableros, alternar la visualización del camino más corto, modificar colores de muros e identificar de forma visual las áreas del patrón "42".
