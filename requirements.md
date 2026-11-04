# Especificaciones del Proyecto: A-Maze-ing (Versión 2.2)

> *Este proyecto forma parte del currículum de 42. El objetivo principal es crear tu propio generador de laberintos y mostrar su resultado de forma visual, aplicando algoritmos de grafos y buenas prácticas de ingeniería de software.*

---

## 1. Reglas Generales y Entorno
- **Lenguaje**: Python 3.10 o superior.
- **Norma de estilo**: El código DEBE cumplir estrictamente con `flake8`.
- **Tipado**: Obligatorio usar *type hints* (`typing`) en funciones y variables.
- **Análisis Estático**: El código DEBE pasar `mypy` sin errores.
- **Gestión de Errores (Anti-Crash)**:
  - Manejo elegante de excepciones mediante bloques `try-except` (archivos no encontrados, mala sintaxis, parámetros imposibles).
  - Un *crash* inesperado durante la evaluación se considera como programa no funcional (suspenso directo).
- **Recursos y Memoria**: Uso obligatorio de *context managers* (`with open(...)`) para evitar *leaks* de archivos o conexiones.
- **Documentación interna**: Funciones y clases deben incluir *docstrings* según PEP 257 (estilo Google o NumPy).
- **Archivos ignorados**: Se requiere un `.gitignore` para excluir artefactos de Python (`__pycache__`, etc.).

---

## 2. Requisitos del Makefile
Debe incluir las siguientes reglas exactas:
- `install`: Instalar dependencias usando un gestor (ej. pip, uv, pipx).
- `run`: Ejecuta el script principal (`a_maze_ing.py`).
- `debug`: Ejecuta el script usando un depurador (ej. `pdb`).
- `clean`: Elimina archivos temporales y cachés (`__pycache__`, `.mypy_cache`, etc.).
- `lint`: Ejecuta `flake8 .` y `mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs`.
- `lint-strict` *(Opcional)*: Ejecuta `flake8 .` y `mypy . --strict`.

---

## 3. Uso y Archivo de Configuración
### 3.1. Ejecución CLI
```bash
python3 a_maze_ing.py config.txt
```
*(El archivo principal DEBE llamarse exactamente `a_maze_ing.py`).*

### 3.2. Formato del Config (`config.txt`)
- Estructura: Pares `KEY=VALUE`, uno por línea.
- Comentarios: Las líneas que empiecen con `#` deben ser ignoradas.
- **Keys obligatorias:**
  - `WIDTH` (Ancho en celdas)
  - `HEIGHT` (Alto en celdas)
  - `ENTRY` (Coordenadas de entrada, ej: `0,0`)
  - `EXIT` (Coordenadas de salida, ej: `19,14`)
  - `OUTPUT_FILE` (Nombre del archivo resultante)
  - `PERFECT` (Booleano: `True` o `False`)
- **Nota:** Se debe proveer un `config.txt` por defecto en el repositorio.

---

## 4. Algoritmo y Generación del Laberinto
### 4.1. Lógica Central
- **Aleatoriedad**: Generación aleatoria, pero debe ser reproducible mediante una semilla (*seed*).
- **Forma base**: Cada celda tiene de 0 a 4 paredes (Norte, Este, Sur, Oeste).
- **Límites**: Entrada y Salida deben existir, ser distintas, y estar dentro de los límites del `WIDTH`/`HEIGHT`. El perímetro exterior DEBE tener paredes cerrando el laberinto, salvo por las celdas específicas de entrada y salida (si aplica su lógica en los bordes).
- **Coherencia Matemática**: Si la celda [0,0] tiene una pared al Este, la celda [1,0] DEBE tener una pared al Oeste. (Regla crítica evaluada por `maze_analyzer.py`).
- **Restricción de Espacios**: Prohibidos los grandes espacios abiertos. Un corredor no puede tener más de 2 celdas de ancho (Ej. un bloque abierto de 3x3 es ilegal, pero 2x3 está permitido).

### 4.2. El Patrón "42" (Visual)
- En el laberinto debe dibujarse el número "42" utilizando celdas completamente cerradas (4 paredes).
- **Excepción Anti-Crash**: Si el tamaño (`WIDTH`/`HEIGHT`) es demasiado pequeño para dibujar el "42", el programa NO debe crashear. **DEBES imprimir un mensaje de error por consola** indicando el problema, y generar el laberinto normalmente pero sin el "42".

### 4.3. Modos de Juego (Flag `PERFECT`)
- **PERFECT=True (Laberinto Perfecto)**:
  - Existe un **único** camino válido entre Entrada y Salida.
  - Cero bucles (loops). El resto son caminos sin salida (*dead-ends*).
- **PERFECT=False (Modo Pac-Man)**:
  - Conectividad Total: Cada pasillo debe ser accesible.
  - Espacios Abiertos: Las 4 esquinas y el centro deben ser pasillos abiertos (jugables).
  - Vías de escape: Debe ofrecer **al menos 2 rutas independientes** (bucles) para que el jugador nunca quede acorralado sin opción de huir. (Un laberinto perfecto con una sola pared quitada no es suficiente).
  - Tolerancia de *dead-ends*: Se toleran muy pocos callejones sin salida. (0 callejones es la meta ideal y da Bonus).

---

## 5. Formato del Archivo de Salida (Output)
El formato debe seguirse al milímetro para que los scripts externos puedan validarlo.

### 5.1. Codificación Hexadecimal de Paredes
Se codifica un dígito Hexadecimal por celda, activando bits según las paredes cerradas:
- Bit 0 (LSB - Valor 1): Pared NORTE.
- Bit 1 (Valor 2): Pared ESTE.
- Bit 2 (Valor 4): Pared SUR.
- Bit 3 (Valor 8): Pared OESTE.
*(Ejemplo: `3` en hexadecimal (0011 binario) significa Sur y Oeste ABIERTOS; Norte y Este CERRADOS).*

### 5.2. Estructura del Documento
1. Filas del laberinto (una línea por fila).
2. **Una línea en blanco** (justo después de la última fila del laberinto).
3. Coordenadas de la entrada (siguiente línea).
4. Coordenadas de la salida (siguiente línea).
5. Camino solución usando exclusivamente las letras `N`, `E`, `S`, `W` (sin espacios ni comas).
6. **Todas** las líneas (incluida la última) deben terminar con un salto de línea `\n`.

---

## 6. Interfaz de Usuario y Renderizado (UI)
- **Motor Visual**: ASCII en Terminal **O** Gráfico usando MiniLibX (MLX).
- **Visualización Obligatoria**: Paredes claras, ubicación de Entrada, Salida y dibujado del camino más corto.
- **Interacciones por Teclado Requeridas**:
  - Regenerar un nuevo laberinto y mostrarlo.
  - Mostrar/Ocultar el camino de la solución.
  - Cambiar los colores de las paredes (rotar temas).
  - *(Opcional)*: Resaltar con colores especiales el patrón "42".

---

## 7. Reusabilidad del Código y Distribución (Paquetes Python)
- **Aislamiento**: El motor de generación (`MazeGenerator`) debe ser un paquete/módulo Python estándar, totalmente desacoplado de la UI y de `a_maze_ing.py`. Puedes separar tu código en múltiples archivos `.py` (ej. una carpeta `mazegen/` con `__init__.py`).
- **Instanciación y Uso**: El módulo debe permitir instanciarse pasándole parámetros custom (ej. tamaño, semilla) y extraer la estructura y al menos una solución.
- **Construcción del Archivo de Distribución (Wheel/Tarball)**:
  - Todo este módulo reusable debe poder instalarse vía `pip`.
  - Debes compilar/empaquetar tu código en un **ÚNICO ARCHIVO de distribución** (`.whl` o `.tar.gz`, mejor `.whl`).
  - Nombre del archivo/paquete: `mazegen-*` (ej. `mazegen-1.0.0-py3-none-any.whl`).
  - **Este archivo comprimido (`.whl`) DEBE estar situado en la raíz del repositorio de Git.**
  - El evaluador desinstalará, compilará e instalará de nuevo este paquete. Debes proveer en Git todo lo necesario para hacer el *build* (ej. `pyproject.toml`).
- **Licencia**: Un archivo `LICENSE.md` en la raíz del repositorio, especificando explícitamente una licencia (ej. MIT) que permita a proyectos futuros reutilizar y distribuir tu código generador.

---

## 8. El Archivo `README.md`
El README debe incluir OBLIGATORIAMENTE las siguientes secciones:
1. **Cabecera**: La primera línea debe estar en cursiva y ser exactamente:
   *This project has been created as part of the 42 curriculum by <tu_login1>[, <tu_login2>...].*
2. **Description**: Resumen y objetivos del proyecto.
3. **Instructions**: Cómo compilar (Makefile), instalar el entorno y uso del CLI.
4. **Resources & AI Usage**:
   - Referencias clásicas leídas.
   - Declaración de si se usó Inteligencia Artificial, y de forma específica: **qué tareas se delegaron y para qué partes del código**.
5. **Config File Format**: Explicación de la estructura completa del `config.txt`.
6. **Algorithm Design**: ¿Qué algoritmo se usó para generar el laberinto, y por qué se eligió?
7. **Reusability**: Instrucciones claras de cómo importar tu módulo `mazegen` reutilizable y cómo usarlo.
8. **Team & Project Management**:
   - Roles de cada miembro.
   - Planificación anticipada vs realidad al final.
   - Qué funcionó bien y qué se podría mejorar.
   - Herramientas externas usadas (Trello, Jira, Git, etc).

---

## 9. Bonificaciones (Bonuses)
1. **Modo Braided Perfecto**: Un laberinto generado (con `PERFECT=False`) que tiene exactamente **0** *dead-ends*. Totalmente conectado, donde el script `--max-dead-ends 0` arroje éxito.
2. **Múltiples Algoritmos**: Soportar distintos algoritmos de generación intercambiables.
3. **Animación UI**: Mostrar de forma animada cómo se va construyendo el laberinto visualmente.

---
**Nota de Evaluación**: Durante la corrección se pedirá hacer un pequeño cambio/añadido en caliente (modificar un color, añadir una validación, cambiar una tecla). El código debe ser lo suficientemente limpio para poder hacerlo en minutos.
