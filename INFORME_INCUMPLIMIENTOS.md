# A-Maze-ing · Auditoría de incumplimientos del subject v2.2

**Revisión del 19 de noviembre de 2026.** Rama `ultimos-cambios`, commit `9685ad1`. Ejecución en Debian WSL con Python 3.13.5. La referencia es el PDF inglés v2.2 facilitado con el proyecto. Las páginas citadas son las **impresas al pie**. Los enlaces abren la hoja correspondiente del PDF, cuya portada cuenta como primera hoja. [Enunciado completo](../en.subject.pdf)

**Dictamen.** La entrega tiene fallos obligatorios reproducibles. Los de mayor impacto son una excepción sin capturar con un argumento corriente, la aceptación de configuraciones inválidas, la pérdida del «42» en un tablero donde cabe y la ausencia del paquete instalable en Git. Además, la generación está expuesta mediante funciones y el capítulo VI exige una clase generadora. Las 121 pruebas del proyecto pasan. Algunas comprueban expresamente que se mantenga un comportamiento incompatible con el enunciado.

**Corrección del análisis anterior.** El `maze_analyzer.py` de la raíz acepta los tableros Pac-Man de 9×6 y 20×15 que antes se habían señalado por sus callejones. Con el umbral de bonus cuenta **cero callejones reales** en esos ejemplos. El defecto de `PERFECT=Trsue` está en la lectura de la configuración. El tablero que se obtiene después puede ser perfectamente jugable. [Resultados del analizador](#analizador)

| Qué conviene comprobar primero en defensa | Resultado |
|---|---|
| Ejecutar el programa con un directorio como configuración | Excepción de Python sin capturar. [§ 1](#errores) |
| Quitar `PERFECT` o introducir una errata | El programa acepta el archivo y escoge un modo por su cuenta. [§ 2](#perfect) |
| Escribir una línea mal formada o un nombre de salida con `=` | El lector descarta parte del contenido y puede escribir otro archivo. [§ 3](#sintaxis) |
| Generar un tablero amplio cuya entrada o salida coincida con el dibujo centrado | El «42» desaparece por completo. Hay una colocación válida a una fila de distancia. [§ 4](#patron) |
| Usar el generador desde otro proyecto y descargar la entrega de Git | La API funciona mediante funciones. El clon carece de archivo instalable en la raíz. [§ 5](#clase) · [§ 6](#paquete) |
| Ejecutar el lint prescrito y comparar el README con el producto | Hay diferencias en el alcance del lint, en la documentación de la configuración y en detalles de tipado y docstrings. [§ 7](#lint) · [§ 8](#formato) · [§ 9](#tipos) |

### Qué versión se probó

- **Git.** `git show HEAD:config.txt` devuelve 20×15, `ENTRY=1,1`, `EXIT=19,14`, `PERFECT=True` y `ALGORITHM=backtracker`, sin semilla fijada. Este es el ejemplo que recibiría quien clonase el commit.
- **Directorio de trabajo.** En el momento de esta revisión, `config.txt` contiene 9×6, `ENTRY=0,0`, `EXIT=8,5`, `PERFECT=Trsue`, `ALGORITHM=backtracker` y `seed=42`. El caso 20×15 con entrada `9,9` se reprodujo con una configuración temporal. [Configuración de trabajo](config.txt)
- **Analizador.** El archivo está físicamente en la raíz. La línea 7 de `.gitignore` explica por qué no aparece en un listado habitual de Git. Se ejecutó esa copia, con SHA-256 `d59bc22e206d3fe9ae907a6d80e92b6efda5a1e160e7876fdcd0f125c2122db5`. El PDF permite utilizarlo como herramienta de comprobación. [Regla de Git](.gitignore#L7) · [Subject IV.5, p. 10](../en.subject.pdf#page=11)
- **Aislamiento.** Los archivos de salida se generaron en directorios temporales. Las pruebas de entrega se hicieron en un clon temporal del commit, sin copiar la configuración local, la herramienta ignorada ni paquetes construidos previamente.

<a id="errores"></a>

## 1. Hay errores de archivo que terminan en un traceback

> “It must never crash unexpectedly, and must always provide a clear error message to the user.”  
> “If your program crashes due to unhandled exceptions during the review, it will be considered non-functional.”  
> [Subject IV.2, p. 7](../en.subject.pdf#page=8) · [Subject III.1, p. 5](../en.subject.pdf#page=6)

La CLI comprueba que se haya pasado un argumento, pero un argumento con aspecto de ruta puede identificar un directorio, un archivo inexistente o una ruta que atraviesa un archivo ordinario. Python comunica esos casos con excepciones diferentes. `main()` captura `FileNotFoundError` y `PermissionError`. Otras excepciones de entrada/salida salen por la parte superior del programa y muestran al usuario la pila de llamadas. [Apertura de la configuración, líneas 33–56](a_maze_ing.py#L33) · [Excepciones capturadas, línea 140](a_maze_ing.py#L140)

| Caso ejecutado en WSL | Resultado observado |
|---|---|
| `python3 a_maze_ing.py .` | Código 1, traceback y `IsADirectoryError: [Errno 21] Is a directory: '.'`. |
| Pasar `existe.txt/config.txt` cuando `existe.txt` es un archivo ordinario | Código 1, traceback y `NotADirectoryError` antes de leer la configuración. |
| En una configuración correcta, usar `OUTPUT_FILE=config.txt/maze.txt` cuando `config.txt` es el archivo de entrada | El programa llega a la exportación, intenta abrir la ruta y termina con un traceback de `NotADirectoryError`. [Exportación, línea 30](mazegen/exporter.py#L30) |
| Pasar el nombre de un archivo inexistente | Código 1 y un mensaje breve que identifica el archivo. Este control muestra la experiencia que la aplicación ya ofrece para otros errores. |

**Por qué importa.** Un código de salida distinto de cero es apropiado para una entrada inválida. El incumplimiento es dejar escapar la excepción. La propia regla III.1 establece la consecuencia si ocurre durante la revisión. Para verificar la corrección hay que repetir los tres primeros casos, comprobar que el mensaje permite identificar la ruta y el problema, y verificar que la salida carece de traceback. Repetir únicamente el caso de archivo inexistente dejaría el defecto sin detectar.

<a id="perfect"></a>

## 2. `PERFECT` es obligatorio, pero se admite ausente, vacío o mal escrito

> “The following keys are mandatory:” La tabla incluye `PERFECT` y pone `PERFECT=True` como ejemplo.  
> “If the PERFECT flag is not activated (the default), the maze must instead be a board directly usable by a Pac-Man-like game.”  
> [Subject IV.3, p. 7](../en.subject.pdf#page=8) · [Subject IV.4, p. 8](../en.subject.pdf#page=9)

La primera regla define **qué debe contener el archivo**. La segunda describe **qué clase de tablero corresponde al indicador desactivado**. Se pueden cumplir ambas exigiendo la clave y dando a `False` la semántica Pac-Man. La configuración de ejemplo del PDF también utiliza `True`, por lo que escoger explícitamente un laberinto perfecto en el archivo versionado es válido.

`build_maze()` comprueba la presencia de cinco campos y deja fuera el sexto, `PERFECT`. Si este falta o queda vacío, se asigna `"true"`. Para los demás valores, la decisión se reduce a si la cadena figura en `("true", "1", "yes")`. Cualquier errata que quede fuera termina en `False`. El modelo reutilizable también define `perfect=True` como valor por omisión. [Campos obligatorios, línea 74](a_maze_ing.py#L74) · [Conversión, líneas 102–118](a_maze_ing.py#L102) · [Modelo, línea 58](mazegen/maze.py#L58)

| Entrada probada | Qué se obtuvo |
|---|---|
| Se elimina la línea `PERFECT` del caso 20×15 con semilla 42 | Código 0 y un archivo idéntico byte a byte al del caso con `True`. El analizador informa de cero ciclos y lo clasifica como perfecto. |
| `PERFECT=` en ese mismo caso | Mismo archivo y código 0. El programa ha sustituido un valor vacío por una decisión de generación. |
| `PERFECT=Trsue` en la configuración de trabajo | Código 0, sin aviso. Se genera el tablero de dos ciclos clasificado como `Pac-Man-USABLE`. Una transposición de letras puede cambiar por completo el modo que pretendía pedir la persona. |

La suite hace explícita la discrepancia. Un test espera `True` cuando falta la clave y otro acepta `"anything"` como falso. Por eso el resultado verde de pytest coexiste con este fallo. Los casos de aceptación deberían distinguir una clave ausente, un valor vacío, una errata y los dos modos válidos. Los alias adicionales documentados pueden ser una decisión del proyecto siempre que los errores sigan siendo detectables. [Pruebas de valores desconocidos, línea 180](tests/test_input.py#L180) · [Prueba del campo ausente, línea 218](tests/test_input.py#L218)

<a id="sintaxis"></a>

## 3. El parser acepta sintaxis incompleta y puede escribir en un nombre distinto del solicitado

> “The configuration file must contain one ‘KEY=VALUE‘ pair per line.”  
> “Your program must handle all errors gracefully: invalid configuration, file not found, bad syntax, impossible maze parameters, etc.”  
> [Subject IV.2–IV.3, p. 7](../en.subject.pdf#page=8)

El lector comprueba si hay un `=`. Después divide **toda** la línea por ese carácter y conserva los fragmentos primero y segundo. También permite una clave vacía. La tabla de configuración posterior solo consulta las claves conocidas. Así, si las seis obligatorias ya existen, una línea adicional `=olvidada` puede atravesar ambas etapas y terminar con código 0. [Parser, líneas 35–48](a_maze_ing.py#L35)

- **Un entero mal formado se convierte en uno válido.** `WIDTH=20=error` produce el mismo archivo que `WIDTH=20` con el resto de parámetros y la semilla iguales. El sufijo desaparece antes de la conversión a entero. El programa da por buena una anchura cuyo valor completo no es un número.
- **Un nombre de archivo se recorta silenciosamente.** Con `OUTPUT_FILE=antes.txt=despues.txt` se crea `antes.txt`. El enunciado deja margen para decidir si se admite un segundo `=` dentro de un nombre. Según la interpretación elegida, el programa puede conservar el valor íntegro o rechazar la línea. Escribir en otro destino sin avisar es el defecto observable. El test llamado `test_parse_config_keeps_values_after_equals` incluso espera `"maze"` al leer `OUTPUT_FILE=maze=backup.txt`. [Prueba del parser, línea 93](tests/test_input.py#L93)
- **El tratamiento de `#` también afecta al nombre.** El subject obliga a ignorar las líneas que *empiezan* con `#`. El proyecto amplía esa regla a los comentarios al final de línea y los documenta. Como corta desde cualquier `#`, `OUTPUT_FILE=antes.txt#despues.txt` también crea `antes.txt`. Esto importa si el carácter formaba parte del nombre. El PDF no define un mecanismo de escape. Este caso ilustra una decisión de formato que conviene dejar inequívoca. [Parser, línea 36](a_maze_ing.py#L36) · [Formato documentado, línea 72](README.md#L72)

**Criterio comprobable.** Un fichero mal formado debe identificar la línea o el valor que requiere atención. Si se permite un valor con `=`, el nombre creado debe coincidir con el solicitado. Un buen test comprueba el nombre real que aparece en el directorio y la ausencia de un archivo con nombre recortado.

<a id="patron"></a>

## 4. El «42» desaparece en tableros donde sí cabe

> «When visually represented (see below), the maze must contain a visible “42” drawn by several fully closed cells.»  
> «The “42” pattern may be omitted in case the maze size does not allow it (i.e. too small).»  
> [Subject IV.4, p. 8](../en.subject.pdf#page=9)

El proyecto dibuja el número con 20 celdas cerradas dentro de un rectángulo de 7×5. Calcula **un solo origen**, centrado. Si la entrada o la salida coinciden con una celda del dibujo, `apply_pattern_42()` devuelve `False` de inmediato. El menú o la ejecución no interactiva muestran un aviso y generan el tablero sin el patrón. El README documenta esa conducta. El PDF limita la excepción al tamaño insuficiente y deja libre la posición del número. [Cálculo del origen, línea 23](mazegen/pattern.py#L23) · [Abandono por colisión, línea 87](mazegen/pattern.py#L87) · [README, línea 140](README.md#L140)

**Contraejemplo completo.** Tablero 20×15, `PERFECT=True`, `ALGORITHM=backtracker`, `SEED=42`, entrada `9,9` y salida `19,14`. La CLI termina con código 0, anuncia `Pattern '42' cannot be placed in this maze, generating without it.` y escribe **cero dígitos `F`** en las 15 filas de la cuadrícula. `F` significa cuatro paredes cerradas. También se reprodujo con entrada `1,1` y salida `9,9`.

**Prueba de que hay espacio.** En memoria se tomaron exactamente las mismas 20 celdas, se mantuvo su coordenada horizontal y se restó uno a la vertical. En el primer caso, el propio generador produjo un tablero validado, con **20 celdas `F` y un camino de 143 pasos**. En el segundo produjo 20 y un camino de 154 pasos. Las dimensiones y ambos extremos permanecieron fijos en cada prueba. En cambio, en un tablero de 5×5 el dibujo de siete columnas sí excede el ancho y el aviso es apropiado.

**Implicación para la defensa.** El analizador también puede llamar `PERFECT` al tablero que perdió el «42». Ese veredicto mide los ciclos de los corredores. Una prueba específica debe comprobar la presencia del dibujo, que consta de sus celdas cerradas y que los corredores siguen conectados con los extremos configurados. [Lectura de celdas cerradas en el analizador](maze_analyzer.py#L171) · [Veredicto de laberinto perfecto](maze_analyzer.py#L398)

<a id="clase"></a>

## 5. Se puede importar el paquete, pero falta la clase que implemente la generación

> “You must implement the maze generation as a unique class (e.g., ‘MazeGenerator‘) inside a standalone module that can be imported in a future project.”  
> “Instantiate and use your generator, with at least a basic example.”  
> [Subject VI, p. 14](../en.subject.pdf#page=15)

Aquí hay dos obligaciones verificables por separado. Una es reutilizar el motor desde otro proyecto. La otra es poder **instanciar el generador como clase**. La primera funciona. La segunda se comprueba viendo qué objeto se crea en el ejemplo público y qué código decide cómo se construye el laberinto.

El ejemplo del README instancia `Maze`. Ese objeto almacena dimensiones, celdas, semilla, entrada, salida y modo, y sabe consultar o modificar paredes. Después, quien usa la biblioteca llama por separado a `apply_pattern_42(maze)` y `generate(maze)`. Esta última es una **función de módulo** que modifica el objeto y devuelve `None`. La elección entre Prim y *backtracker*, el trenzado y los reintentos viven en `generate_steps()`, otra función de módulo. La clase `Step` que aparece en ese archivo representa un paso de la animación. [Modelo `Maze`](mazegen/maze.py#L37) · [Generación paso a paso](mazegen/generator.py#L252) · [Función `generate`](mazegen/generator.py#L303) · [Ejemplo de uso](README.md#L184)

**Consecuencia práctica.** Con la API instalada se pueden obtener la cuadrícula y la solución. A quien evalúe el capítulo VI le seguirá faltando el ejemplo de *instanciar el generador* porque el objeto responsable de coordinar la generación carece de esa interfaz. Una solución compatible con el texto puede dar esa responsabilidad a una clase existente o incorporar una clase generadora. El nombre `MazeGenerator` es solo el ejemplo del PDF. Se pueden conservar los algoritmos auxiliares y el solucionador BFS. Para cerrar el hallazgo, el ejemplo del README y la documentación incluida en el paquete deben usar la clase real, con tamaño o semilla configurables y acceso al resultado. [Subject VI, pp. 14–15](../en.subject.pdf#page=16) · [API pública](mazegen/__init__.py#L10)

<a id="paquete"></a>

## 6. La raíz del commit carece del archivo instalable exigido

> “This package must be called mazegen-* and the file must be located at the root of your git repository.”  
> “You must provide in your Git repository all needed elements to build the package.”  
> [Subject VI, p. 14](../en.subject.pdf#page=15) · [Entrega y defensa, capítulo IX, p. 19](../en.subject.pdf#page=20)

El capítulo exige **el paquete ya construido** y **los elementos para volver a construirlo**. En el commit auditado, `git ls-tree --name-only HEAD` muestra el directorio de fuentes `mazegen/`, `pyproject.toml` y el Makefile. No contiene ningún `mazegen-*.whl` ni `mazegen-*.tar.gz` en la raíz. Tampoco había un archivo con esos nombres en la raíz de trabajo al iniciar la auditoría. Por eso, quien clone el commit y ejecute directamente la instrucción del README para instalar el wheel por nombre carece de ese archivo.

La reconstrucción sí está verificada. En un clon temporal, `make build` produjo `mazegen-1.0.0-py3-none-any.whl` y `mazegen-1.0.0.tar.gz` y los copió a la raíz. Se instaló cada formato en su propio entorno, con las dependencias de `uv.lock` precargadas, y el ejemplo del README importó la copia instalada y exportó su `maze.txt`. La licencia MIT de la raíz permite reutilizar y distribuir el código. [Regla de construcción, líneas 15–17](Makefile#L15) · [Metadatos del paquete](pyproject.toml#L5) · [Instrucciones de instalación](README.md#L164) · [Licencia](LICENSE.md)

**Criterio de entrega.** Basta un formato admitido. La prueba decisiva consiste en clonar la revisión que se va a entregar y localizar el archivo en su raíz **antes de construir nada**. Después se puede comprobar que instalar el archivo y reconstruirlo desde las fuentes siguen funcionando. La última línea de `make build` termina en `|| true` y silencia los errores de copia. Aunque en WSL la copia funcionó, inspeccionar la raíz del clon comprueba directamente el entregable.

<a id="lint"></a>

## 7. `make lint` pasa sobre una selección diferente a la prescrita

> “lint: Execute the commands flake8 . and mypy .” La misma línea especifica los cinco indicadores obligatorios de mypy.  
> [Subject III.2, p. 6](../en.subject.pdf#page=7)

El Makefile obtiene los nombres con `git ls-files -co --exclude-standard '*.py'`. Incluye archivos Python versionados y archivos nuevos que Git no ignore. A flake8 y mypy les entrega esa lista en lugar del argumento `.`. Los cinco indicadores exigidos de mypy sí aparecen. El objetivo opcional `lint-strict` utiliza la misma selección de archivos. [Variable `FILES`, línea 6](Makefile#L6) · [Objetivos de lint, líneas 27–34](Makefile#L27)

| Ejecución en un clon limpio de WSL, con el entorno creado por `make install` | Resultado |
|---|---|
| `make lint` y `make lint-strict` | Ambos terminan con código 0. Mypy informa de 14 archivos de fuentes. |
| `uv run mypy . --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs` | Código 0, también sobre 14 archivos. |
| `uv run flake8 .` | Código 1. En esta ejecución todas las incidencias impresas pertenecían al directorio `.venv/` creado por la instalación. |

La diferencia es observable con el entorno que instala el propio proyecto. **Las fuentes del equipo pasaron flake8**. El objetivo del Makefile evita los avisos del entorno porque cambia el conjunto de archivos que comprueba. También explica por qué el analizador local, que Git ignora, queda fuera de `$(FILES)`. Para comprobar el cumplimiento conviene ejecutar las órdenes literales tras la instalación y definir de forma expresa el tratamiento de las dependencias y herramientas externas.

<a id="formato"></a>

## 8. Hay entradas viables que se rechazan y el README omite las restricciones reales

> La tabla de IV.3 describe `WIDTH` como “Maze width (number of cells)” y `OUTPUT_FILE` como “Output filename”. El capítulo VII exige “The complete structure and format of your config file.”  
> [Subject IV.3, p. 7](../en.subject.pdf#page=8) · [Subject VII, p. 16](../en.subject.pdf#page=17)

**Límites de dimensiones.** El modelo obliga a que ancho y alto estén ambos entre 5 y 50, incluidos. Se rechazaron con código 1 tanto un 3×3 perfecto con extremos distintos como un 51×15 perfecto. El PDF no fija ese intervalo. Sí permite omitir el «42» con aviso cuando no cabe. En el caso 3×3, las filas hexadecimales `D53`, `956` y `C57` dibujan un solo camino, con bordes cerrados y sin una superficie 3×3 abierta. Desde `0,0` se llega a `2,2` siguiendo `EESWWSEE`. El analizador clasificó ese archivo de control como `PERFECT`. [Límites de tamaño, líneas 75–83](mazegen/maze.py#L75) · [Excepción por tamaño, IV.4, p. 8](../en.subject.pdf#page=9)

**Nombre y ubicación de salida.** El código exige la terminación literal `.txt` y rechaza las rutas que contengan `../`. En WSL, `OUTPUT_FILE=board.map` y `OUTPUT_FILE=../resultado.txt` se rechazaron antes de exportar. El enunciado da `maze.txt` como ejemplo y regula el contenido del archivo. No fija ese sufijo ni restringe el directorio a la carpeta actual. Un nombre sin esa terminación puede contener exactamente la cuadrícula y los metadatos prescritos. [Validación de rutas, líneas 115–126](mazegen/maze.py#L115) · [Formato del contenido, IV.5, p. 9](../en.subject.pdf#page=10)

**Alcance del requisito.** El texto deja abiertos los límites de recursos y los permisos reales del sistema. Los casos probados documentan restricciones adicionales, incluido el rechazo de un laberinto pequeño realizable. La tabla del README se presenta como formato completo y omite el intervalo 5–50, el sufijo obligatorio y la restricción de rutas. También declara `PERFECT` obligatorio pese a que el programa lo admite ausente. Quien siga únicamente la documentación puede escribir un archivo razonable que el programa rechace o creer que detectará una errata que en realidad pasa inadvertida. [Formato descrito, líneas 70–97](README.md#L70)

El README también describe el bonus como «cada celda» con un máximo de dos paredes. El analizador de la asignatura permite ciertas celdas de una sola salida cuando las demás paredes dan al borde o al «42». Una formulación precisa distinguiría los callejones reales de los encerrados. Este ajuste de documentación conserva el veredicto positivo de los ejemplos del anexo. [Explicación del algoritmo](README.md#L129) · [Afirmación del bonus](README.md#L262)

**Instrucciones de arranque en una shell nueva.** VII también exige una sección de instrucciones con la información relevante para la instalación y la ejecución. El README identifica Pydantic y ofrece dos formas de arrancar. `make install` instala Pydantic dentro de `.venv`. En el Debian ensayado, ejecutar la primera forma con el `python3` del sistema desde una shell sin activar el entorno produjo `ModuleNotFoundError: No module named 'pydantic'`. La misma CLI terminó con código 0 al usar `.venv/bin/python`, y `make run` selecciona el entorno automáticamente. Para seguir el primer comando habría que explicar cómo activar `.venv` en esa shell. Otras formas comprobables de seleccionar el entorno son invocar directamente su intérprete o usar `uv run python`. [Subject VII, p. 16](../en.subject.pdf#page=17) · [Requisitos previos](README.md#L21) · [Comandos de ejecución](README.md#L42) · [Objetivo de instalación](Makefile#L12)

<a id="tipos"></a>

## 9. Falta una anotación explícita y hay docstrings que se apartan de PEP 257

> “Your code must include type hints for function parameters, return types, and variables where applicable” y “Include docstrings in functions and classes following PEP 257”.  
> [Subject III.1, p. 5](../en.subject.pdf#page=6)

`DataValidationError.__init__` anota `errors: list[str]` y omite el tipo de retorno. La firma explícita sería `def __init__(self, errors: list[str]) -> None:`. Mypy admite el constructor tal como está y tanto el lint obligatorio como el estricto del proyecto pasan. Para cumplir la exigencia de la firma explícita basta con añadir `-> None` al constructor. [Constructor, línea 15](mazegen/errors.py#L15)

Se inspeccionaron las 141 funciones y clases de los 14 archivos Python versionados. Todas tienen docstrings. Hay diferencias puntuales respecto de la convención que cita el PDF. Por ejemplo, `_wall_count` empieza con la frase nominal `Number of closed walls of a cell.`. PEP 257 recomienda que una docstring de una línea exprese la acción de la función en imperativo. En `_opens_big_area`, el resumen se parte entre dos líneas y las comillas de cierre quedan al final de la segunda, donde PEP 257 prescribe cerrar por separado cuando la docstring ocupa varias líneas. Son detalles formales de documentación. La generación y el cálculo de paredes funcionan independientemente de su redacción. [Primer ejemplo, línea 56](mazegen/generator.py#L56) · [Segundo ejemplo, líneas 140–142](mazegen/generator.py#L140) · [PEP 257, convención para docstrings](https://peps.python.org/pep-0257/#one-line-docstrings)

## Observaciones que requieren una lectura cuidadosa del subject

- **Entrega de pruebas.** III.3 pide crear pruebas y las describe como “not submitted or graded”. `git ls-files tests` devuelve cuatro archivos versionados. Esto constituye una diferencia formal respecto a «no entregadas». El texto tampoco establece una penalización concreta por incluirlas. Sí se pudo utilizar la suite para contrastar las decisiones de diseño. [Subject III.3, p. 6](../en.subject.pdf#page=7) · [Directorio de pruebas](tests/)
- **Primera generación en terminal.** El capítulo V exige “Re-generate a new maze and display it.” En una terminal interactiva primero aparece `Generate`. El archivo se escribe cuando se pulsa `1`. Con la entrada estándar redirigida se genera y exporta directamente. Se verificaron la regeneración y los controles de ruta y color. El enunciado no fija expresamente el instante de la primera generación. La primera pantalla queda como observación de uso y los controles obligatorios se pudieron verificar. [Subject IV.1–IV.2, p. 7](../en.subject.pdf#page=8) · [Subject V, p. 11](../en.subject.pdf#page=12) · [Ramas de ejecución](menu.py#L212)
- **Evolución del plan en el README.** VII pide “Your anticipated planning and how it evolved until the end”. El texto explica el análisis inicial, el reparto flexible y la revisión mediante pull requests. La retrospectiva menciona refactorizaciones relacionadas con casos límite. Cuesta identificar qué se pensaba hacer inicialmente y qué ajuste concreto se hizo durante el proyecto. Una comparación entre la previsión inicial y un cambio real del proyecto completaría ese apartado. [Subject VII, p. 17](../en.subject.pdf#page=18) · [Planificación](README.md#L219) · [Retrospectiva](README.md#L231)

<a id="analizador"></a>

## Anexo A. Qué dice realmente el analizador de la raíz

El capítulo VIII vincula el bonus al comando `--max-dead-ends 0`. El analizador distingue dos tipos de celda con una única salida. Una cuenta como **callejón real** si se podría abrir otra de sus paredes hacia una celda ordinaria dentro del tablero. Si todas sus paredes restantes dan al exterior o a celdas completamente cerradas, cuenta como **encerrada**. Solo los reales se comparan con el máximo, cuyo valor por defecto es 2. Estar meramente al lado del «42» tampoco basta para quedar exento. [Subject IV.5, p. 10](../en.subject.pdf#page=11) · [Subject VIII, p. 18](../en.subject.pdf#page=19) · [Clasificación exacta, líneas 303–326](maze_analyzer.py#L303)

Todos los casos siguientes se generaron mediante la CLI. La semilla fue 42. El veredicto procede de ejecutar el script de la raíz con `--max-dead-ends 0`.

| Configuración | Algoritmo | Celdas `F` | Ciclos independientes | Callejones reales / encerrados | Veredicto |
|---|---|---:|---:|---:|---|
| 9×6, `0,0` → `8,5`, `Trsue` local | Backtracker | 20 | 2 | 0 / 5 | `Pac-Man-USABLE`, `bonus-grade` |
| 9×6, mismos extremos, `False` | Prim | 20 | 2 | 0 / 5 | `Pac-Man-USABLE`, `bonus-grade` |
| 20×15, `1,1` → `19,14`, `False` | Backtracker | 20 | 40 | 0 / 3 | `Pac-Man-USABLE`, `bonus-grade` |
| 20×15, mismos extremos, `False` | Prim | 20 | 68 | 0 / 3 | `Pac-Man-USABLE`, `bonus-grade` |
| 20×15, mismos extremos, `True` | Backtracker | 20 | 0 | 31 / 3 | `PERFECT`. El modo perfecto admite callejones. |

Los cinco callejones del primer caso existen como celdas de una sola salida, pero **los cinco se clasifican como encerrados**. En ese tablero sería incorrecto deducir una infracción de IV.4 o denegar el bonus sumando ambas columnas. Para la configuración local, el fallo demostrado ocurre antes de la generación, al aceptar el valor mal escrito.

**Por qué el generador obtiene ese resultado.** En modo no perfecto, `_limit_walls()` visita cada celda que queda fuera del dibujo. Si solo tiene una salida, busca una pared que pueda abrir hacia otra celda jugable. Si las opciones preferidas formarían un bloque abierto de 2×2, la función todavía intenta abrir una como último recurso. Solo abandona esa celda con una salida cuando se ha quedado sin vecinos aptos. Las aperturas posteriores pueden sumar salidas. Esto explica cómo pueden sobrevivir los huecos forzados por el dibujo. Hay una diferencia entre los dos validadores: `has_valid_layout()` exceptúa de su comprobación de grado a cualquier celda adyacente al patrón, mientras que el analizador oficial examina cada pared cerrada para decidir si se podría abrir. Para interpretar un archivo exportado se aplicó esta segunda definición. [Apertura de callejones](mazegen/generator.py#L213) · [Último recurso](mazegen/generator.py#L244) · [Validador interno](mazegen/maze.py#L364) · [Validador del analizador](maze_analyzer.py#L320)

**Comprobación ampliada.** Se escribieron y volvieron a leer 156 archivos a través de la biblioteca, con entrada `(0,0)` y salida en la esquina inferior derecha. Se cruzaron los dos algoritmos, los dos modos y las semillas `0`, `42` y `241` con trece tamaños (5×5, 6×8, 7×5, 7×7, 7×15, 8×7, 8×8, 9×7, 10×8, 12×12, 20×15, 27×18 y 50×50). Las funciones del analizador de la raíz clasificaron los **78 perfectos como `PERFECT`** y los **78 no perfectos como `bonus-grade`** con el umbral de cero. En los mismos archivos se decodificaron las paredes y se verificaron, por separado, los bordes, la simetría entre vecinos, la conectividad de los corredores y la ausencia de zonas 3×3 abiertas. Se recorrió cada solución `NESW` y su longitud coincidió con la distancia mínima calculada por búsqueda en anchura. Estos resultados se refieren a las configuraciones ensayadas.

El analizador lee la cuadrícula y las coordenadas del pie del archivo. No recibe el archivo de configuración, no comprueba que las `F` dibujen un «42» reconocible y no recorre la tercera línea del pie para verificar la solución. Además, para un tablero analizable devuelve código 0 después de imprimir el informe, incluso si el veredicto textual es desfavorable. De ahí la importancia de leer `Verdict` y de comprobar por separado el modo solicitado, el dibujo y el camino mínimo. En la auditoría se contrastaron las soluciones exportadas mediante una búsqueda en anchura independiente. [Lectura del pie, líneas 125–131](maze_analyzer.py#L125) · [Veredictos](maze_analyzer.py#L369) · [Código de salida, líneas 511–523](maze_analyzer.py#L511)

## Anexo B. Reproducción en WSL sin sobrescribir la configuración del equipo

Estos ejemplos parten de una terminal Bash situada en la raíz del proyecto con las dependencias instaladas. El intérprete y el analizador se toman del repositorio. La configuración de prueba y la salida se guardan en un directorio temporal. La redirección de entrada activa el modo no interactivo.

```bash
repo=$(pwd -P)
py="$repo/.venv/bin/python"
trabajo=$(mktemp -d)
cd "$trabajo" || exit 1

cat > base.cfg <<'CONFIG'
WIDTH=20
HEIGHT=15
ENTRY=1,1
EXIT=19,14
OUTPUT_FILE=maze.txt
PERFECT=True
ALGORITHM=backtracker
SEED=42
CONFIG

# Excepción sin capturar usando una ruta existente.
"$py" "$repo/a_maze_ing.py" .

# La clave ausente produce un archivo que el analizador clasifica como PERFECT.
sed '/^PERFECT=/d' base.cfg > sin-perfect.cfg
"$py" "$repo/a_maze_ing.py" sin-perfect.cfg </dev/null
"$py" "$repo/maze_analyzer.py" maze.txt

# Caso donde el dibujo centrado choca con la entrada.
sed 's/^ENTRY=.*/ENTRY=9,9/' base.cfg > colision.cfg
"$py" "$repo/a_maze_ing.py" colision.cfg </dev/null
head -n 15 maze.txt | tr -cd 'Ff' | wc -c

# Caso Pac-Man con cinco callejones encerrados y cero reales.
sed -e 's/^WIDTH=.*/WIDTH=9/' -e 's/^HEIGHT=.*/HEIGHT=6/' \
    -e 's/^ENTRY=.*/ENTRY=0,0/' -e 's/^EXIT=.*/EXIT=8,5/' \
    -e 's/^PERFECT=.*/PERFECT=False/' base.cfg > jugable.cfg
"$py" "$repo/a_maze_ing.py" jugable.cfg </dev/null
"$py" "$repo/maze_analyzer.py" maze.txt --max-dead-ends 0

# Inventario de la revisión auditada, independiente de los resultados anteriores.
git -C "$repo" ls-tree --name-only 9685ad1
git -C "$repo" ls-files tests
```

Para reproducir la **prueba de recolocación** del apartado 4, se puede continuar en la misma shell. El siguiente ejemplo usa el código del proyecto y solo modifica un objeto en memoria. Con la semilla indicada imprime `20 True 143`, que corresponden a las celdas cerradas, al resultado del validador interno y a la longitud del camino.

```bash
(
  cd "$repo" || exit 1
  "$py" -B - <<'PY'
from mazegen import Maze, generate, solve_maze
from mazegen.pattern import keeps_maze_connected, pattern_42_cells

maze = Maze(width=20, height=15, entry=(9, 9), exit=(19, 14),
            perfect=True, seed=42, output_file="maze.txt")
centrado = pattern_42_cells(maze)
assert centrado is not None and maze.entry in centrado
desplazado = {(x, y - 1) for x, y in centrado}
assert all(maze.in_bounds(celda) for celda in desplazado)
assert maze.entry not in desplazado and maze.exit not in desplazado
assert keeps_maze_connected(maze, desplazado)
maze.pattern_cells = desplazado
generate(maze)
print(sum(fila.count("F") for fila in maze.to_hex_rows()),
      maze.has_valid_layout(), len(solve_maze(maze)))
PY
)
```
