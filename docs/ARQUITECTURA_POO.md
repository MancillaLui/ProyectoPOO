# Arquitectura y guía de POO de Aula

## Propósito

Aula es una aplicación web con una API Python y una interfaz React para representar la gestión académica mediante objetos. Permite trabajar con cursos, estudiantes, asistencia, tareas y un examen de práctica. React proporciona la presentación del navegador. La interfaz Tkinter también puede iniciarse con `--escritorio`.

Esta guía explica la estructura implementada y establece cómo incorporar nuevas funciones respetando sus responsabilidades. El proyecto contiene 19 clases académicas, la clase de credenciales, la clase de servicio `SistemaAcademico` y clases gráficas para la ventana, sus vistas y sus componentes.

## Organización de carpetas

```text
ProyectoPOO/
├── README.md
├── .gitignore
├── sistema_educativo.py
├── requirements.txt
├── frontend/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.js
│   └── src/
├── docs/
│   └── ARQUITECTURA_POO.md
├── tests/
│   ├── test_sistema_academico.py
│   ├── test_campos_formulario.py
│   ├── test_persistencia.py
│   └── test_api_web.py
└── gestion_academica/
    ├── __init__.py
    ├── __main__.py
    ├── demo.py
    ├── web/
    │   ├── __init__.py
    │   ├── servidor.py
    │   ├── api.py
    │   ├── esquemas.py
    │   ├── presentacion.py
    │   └── archivos.py
    ├── modelos/
    │   ├── __init__.py
    │   ├── usuarios.py
    │   ├── credencial.py
    │   ├── academico.py
    │   ├── actividades.py
    │   ├── preguntas.py
    │   └── evaluaciones.py
    ├── servicios/
    │   ├── __init__.py
    │   ├── sistema_academico.py
    │   ├── datos_ejemplo.py
    │   └── transacciones.py
    ├── persistencia/
    │   ├── __init__.py
    │   ├── conexion.py
    │   └── repositorios.py
    └── interfaz/
        ├── __init__.py
        ├── aplicacion.py
        ├── tema.py
        ├── componentes.py
        ├── vistas.py
        └── directorios.py
```

| Carpeta | Responsabilidad |
| --- | --- |
| `frontend` | Componentes React y estilos de la interfaz del navegador. |
| `web` | API HTTP, contratos de entrada y presentación pública de las entidades. |
| `modelos` | Entidades académicas, sus relaciones y operaciones sobre su propio estado. |
| `servicios` | Coordinación de casos de uso que involucran varias entidades y el curso activo. |
| `persistencia` | Conexión SQLite, esquema relacional y reconstrucción de entidades. |
| `interfaz` | Ventanas, navegación, formularios, presentación y conversión de entradas. |
| `tests` | Pruebas de los casos de uso y de las reglas que deben mantenerse al reorganizar el código. |
| `docs` | Explicación técnica y material para comprender y exponer el diseño. |

## Responsabilidades y dependencias

```mermaid
flowchart TD
    Inicio[Entradas del programa] --> API[ApiAcademica · FastAPI]
    React[Componentes React] --> API
    API --> Servicio[SistemaAcademico]
    Ventana[Aplicacion · Tkinter] --> Servicio
    Servicio --> Modelo[Entidades de modelos]
    Servicio --> Repositorios[Repositorios]
    Repositorios --> SQLite[(SQLite)]
    Consola[demo.py] --> Modelo
```

`Aplicacion` conserva el estado visual, como la pantalla seleccionada y sus controles. Utiliza `SistemaAcademico` para ejecutar operaciones. El servicio conserva usuarios, cursos, selección académica y estado de revisión del examen de práctica. Delega en las entidades la matrícula, creación de actividades y calificación.

La demostración de consola utiliza directamente los modelos para enseñar su colaboración. Los modelos y el servicio funcionan sin importar Tkinter, por lo que se pueden probar sin abrir ventanas.

Las funciones `main()` actúan como puntos de arranque. Los datos y comportamientos académicos se organizan en clases con responsabilidades concretas. Las funciones de eventos dentro de los formularios conectan controles con métodos del servicio.

## Archivos de entrada y apoyo

### `sistema_educativo.py`

Importa y expone las clases del modelo para conservar el acceso desde el módulo original. `__all__` enumera los nombres exportados al usar `import *`. También importa la función de demostración `main`.

Cuando se ejecuta directamente, el bloque `if __name__ == "__main__"` importa el iniciador del paquete con el alias `iniciar` y lo llama. Cuando otro módulo importa este archivo, puede utilizar sus clases sin abrir una ventana.

### `gestion_academica/__main__.py`

Importa `ArgumentParser` de `argparse` para interpretar las opciones. Inicia la web por defecto, acepta `--escritorio` y `--demo`, y permite configurar el puerto y la apertura del navegador. Si FastAPI está instalado en `.venv`, delega el arranque en su intérprete.

```bash
python sistema_educativo.py
python -m gestion_academica
python -m gestion_academica --demo
```

### Archivos `__init__.py`

Identifican los paquetes regulares de Python y contienen una descripción de su propósito. Cada módulo importa las clases que utiliza desde su ubicación correspondiente.

### `demo.py`

Importa `date` y `timedelta` para las fechas, las clases de usuario, `Curso` y los cuatro tipos de pregunta. Su función `main()` crea usuarios, matrícula, una estructura académica, material, asistencia, una tarea y un examen.

Muestra instanciación, colaboración entre objetos y polimorfismo en la evaluación. Conserva el ejemplo original en consola.

### `README.md` y `.gitignore`

El README presenta el proyecto y explica cómo ejecutarlo. `.gitignore` excluye cachés de Python, el entorno virtual y la base local del seguimiento habitual de Git.

## Modelos y conceptos de POO

### `usuarios.py`

| Clase | Datos y operaciones principales |
| --- | --- |
| `Usuario` | Código, nombre, apellido, correo y contraseña. Autenticación, cambio de contraseña y representación con `__str__`. |
| `Administrador` | Nivel de acceso. Registro de usuarios, asignación de docente y matrícula. |
| `Docente` | Especialidad y cursos. Creación de tareas y exámenes, publicación de materiales y registro de asistencia. |
| `Estudiante` | Grado, sección y cursos. Consulta de cursos, entrega de tareas e inicio de rendiciones. |

**Importaciones.** `ABC` proporciona una base para diseñar abstracciones. `date` permite registrar fechas. Las clases de actividades y evaluaciones se importan para crear sus objetos. `Curso` y `SesionClase` aparecen bajo `TYPE_CHECKING` para las anotaciones.

**Herencia.** Los tres roles heredan de `Usuario`. `super().__init__()` inicializa los datos comunes antes de agregar los atributos específicos del rol.

**Encapsulamiento.** Los atributos `_nombre` y `_correo` se consultan mediante propiedades. Operaciones como `cambiar_contrasenia()` validan y modifican el estado. El prefijo `_` señala uso interno por convención de Python.

**Representación.** `__str__()` permite mostrar una instancia como `Ana Flores (EST01)`.

`Usuario` hereda de `ABC` y actualmente puede instanciarse porque carece de métodos con `@abstractmethod`. Funciona como clase base común. `Pregunta` proporciona el ejemplo de abstracción exigida por Python.

### `academico.py`

| Clase | Responsabilidad |
| --- | --- |
| `Curso` | Asociar docente y estudiantes y crear unidades temáticas. |
| `UnidadTematica` | Guardar título y orden y crear sesiones. |
| `SesionClase` | Reunir fecha, tema, asistencias, materiales, tareas y exámenes. |

**Importaciones.** `date` representa fechas. `TYPE_CHECKING` permite referenciar usuarios y actividades para el análisis de tipos.

**Composición.** El curso crea sus unidades mediante `agregar_unidad()` y una unidad crea sus sesiones mediante `agregar_sesion()`. El diseño expresa que esas partes pertenecen a la estructura del curso.

**Asociación.** Los docentes y estudiantes se relacionan con cursos. Al matricular, el curso incorpora al estudiante y el estudiante incorpora al curso.

**Encapsulamiento.** Las propiedades de listas devuelven copias de las colecciones. Los objetos contenidos siguen siendo las mismas instancias, lo que permite consultar su estado actualizado.

### `actividades.py`

| Clase | Responsabilidad |
| --- | --- |
| `Asistencia` | Asociar estudiante, fecha y estado de asistencia. |
| `MaterialDidactico` | Guardar título, formato y referencia a un archivo. |
| `Tarea` | Guardar instrucciones y límite y registrar entregas. |
| `EntregaTarea` | Asociar tarea y estudiante con el archivo, la fecha, el estado y la nota. |

**Importaciones.** `date` permite comparar fechas. `Path` representa rutas de archivos. `Estudiante` se referencia mediante `TYPE_CHECKING`.

**Estado y comportamiento.** Una entrega inicia en `PENDIENTE`. `enviar()` registra la fecha, asigna `ENTREGADA` o `TARDIA` y registra el objeto en su tarea. `calificar()` valida una nota entre 0 y 20 y cambia el estado a `CALIFICADA`.

**Colaboración.** El estudiante crea una entrega que se registra en la tarea. Cada entrega conserva referencias a su tarea y estudiante.

`MaterialDidactico.descargar()` proporciona un objeto `Path` con la referencia almacenada. Las entregas registran la ruta seleccionada en el equipo.

### `preguntas.py`

Importa `ABC` y `abstractmethod`. `Pregunta` define código, enunciado y puntaje, y declara el contrato `evaluar(respuesta)`.

```python
class Pregunta(ABC):
    @abstractmethod
    def evaluar(self, respuesta: str) -> float:
        """Calcula el puntaje de una respuesta."""
```

| Subclase | Evaluación |
| --- | --- |
| `PreguntaVerdaderoFalso` | Interpreta el texto y compara con el valor correcto. |
| `PreguntaRespuestaCorta` | Compara con la respuesta correcta ignorando mayúsculas y minúsculas. |
| `PreguntaOpcionMultiple` | Compara con la opción correcta. |
| `PreguntaAbierta` | Devuelve cero inicialmente y comunica que necesita revisión manual. |

**Abstracción.** Python exige implementar el método abstracto para instanciar una subclase concreta.

**Herencia y sobrescritura.** Las subclases comparten datos y cada una implementa `evaluar()`. La pregunta abierta también sobrescribe `requiere_revision_manual()`.

**Polimorfismo.** La llamada `pregunta.evaluar(texto)` ejecuta la implementación del tipo real del objeto.

### `evaluaciones.py`

| Clase | Responsabilidad |
| --- | --- |
| `Examen` | Contener preguntas y registrar rendiciones. |
| `RendicionExamen` | Representar un intento, registrar respuestas y calcular su nota. |
| `RespuestaEstudiante` | Relacionar una pregunta con el texto y el puntaje obtenido. |

**Importaciones.** `datetime` registra fecha y hora. `Pregunta` expresa el tipo compartido de las preguntas. `Estudiante` aparece bajo `TYPE_CHECKING`.

**Composición.** Una rendición crea sus objetos `RespuestaEstudiante` al responder.

**Polimorfismo.** La calificación automática delega en `pregunta.evaluar()`. Las preguntas abiertas se revisan mediante `calificar_manual()`, que verifica el rango permitido por la pregunta.

**Encapsulamiento.** El detalle del puntaje queda en cada respuesta. `calcular_nota_final()` suma los puntajes. El máximo depende de las preguntas configuradas, y los ejemplos actuales suman 20.

## La clase de servicio

### `servicios/sistema_academico.py`

`SistemaAcademico` coordina las operaciones de la ventana. Recibe un `Administrador` y un `Docente` en el constructor. Esta inyección de dependencias permite construir un sistema con objetos concretos para pruebas o ejemplos.

Importa las entidades académicas, el decorador transaccional y las herramientas `date` y `timedelta`. Trabaja con objetos académicos y fechas. Sus propiedades `usuarios`, `cursos`, `estudiantes` y `docentes` entregan colecciones para consulta. `curso` proporciona el curso seleccionado y `unidad`, `sesion` y `examen` resuelven los identificadores seleccionados para cada solicitud. Si no se indican, mantienen el primer elemento como valor predeterminado para compatibilidad.

| Método | Colaboración que coordina |
| --- | --- |
| `con_datos_ejemplo()` | Construye un escenario pequeño en memoria para ejemplos y pruebas. |
| `abrir_persistente()` | Abre SQLite y recupera el grafo de entidades o genera los ejemplos iniciales. |
| `registrar_docente()` | Registra un docente que puede asignarse a un curso. |
| `matricular_existente()` | Matricula a un estudiante registrado verificando grado y duplicados. |
| `crear_curso()` | Verifica el código, crea curso y estructura inicial, asigna docente y agrega el examen de práctica. |
| `seleccionar_curso()` | Cambia el curso activo verificando que esté registrado. |
| `matricular_estudiante()` | Crea el estudiante y delega su registro y matrícula en el administrador. |
| `buscar_estudiante()` | Localiza un estudiante matriculado en el curso activo. |
| `registrar_asistencia()` | Valida matrícula y estado antes de delegar en el docente. |
| `crear_tarea()` | Coordina la creación de una tarea de la sesión activa. |
| `entregar_tarea()` | Verifica tarea y estudiante antes de pedir la entrega. |
| `calificar_entrega()` | Verifica la pertenencia de la entrega y solicita su calificación. |
| `responder_examen()` | Valida las respuestas de la práctica y coordina rendición, respuestas y corrección automática. |
| `revisar_respuesta_abierta()` | Coordina la corrección manual, actualiza la nota y registra la revisión. |
| `esta_revisada()` | Consulta si una rendición fue revisada mediante el servicio. |

**POO aplicada.** El servicio conserva estado encapsulado y utiliza composición y colaboración con entidades. `@classmethod` recibe la clase en `cls` para construir una instancia inicializada. El estado de revisión referencia objetos de rendición, evitando confundir identificadores iguales de exámenes de cursos diferentes.

La validación de las respuestas sucede antes de crear una rendición. Si faltan respuestas o el valor de verdadero/falso es inválido, el examen conserva sus intentos previos.

## La interfaz de escritorio

### `interfaz/aplicacion.py`

`Aplicacion` hereda de `tk.Tk`. Su constructor acepta opcionalmente un `SistemaAcademico` que ya tenga un curso activo. Al iniciar normalmente utiliza `SistemaAcademico.abrir_persistente()`.

| Importación | Uso |
| --- | --- |
| `date` | Mostrar la fecha en el pie de la ventana. |
| `tkinter as tk` | Ventana y controles básicos con el alias `tk`. |
| `ttk` | Componentes con estilos, tablas y selectores. |
| `SistemaAcademico` | Acceso a los casos de uso y al estado académico que se presenta. |
| `CampoFormulario`, `Formulario` | Construir el diálogo de creación de cursos. |
| `TemaVisual` | Configurar colores, fuentes y estilos compartidos. |
| Las clases de las seis pantallas | Crear la pantalla seleccionada por el usuario. |

`_estructura()` construye la navegación y el encabezado. `mostrar()` crea la vista correspondiente como un objeto y actualiza la acción principal. `actualizar()` reconstruye la vista activa después de guardar un formulario. Las pantallas consultan las propiedades del servicio y las entidades para mostrar información.

Las vistas definen los métodos de eventos que recogen datos y llaman al servicio. Por ejemplo, `VistaEstudiantes.matricular()` configura un formulario cuyo guardado llama a `sistema.matricular_estudiante()`. La conversión de fechas y números se realiza después de validar el formulario. Los errores `ValueError` del servicio se presentan en el diálogo para permitir una corrección.

**Herencia.** `super().__init__()` inicializa la ventana base.

**Colaboración y responsabilidades.** La ventana controla la presentación, el servicio coordina las operaciones y las entidades administran sus datos y comportamientos. `mainloop()` mantiene activa la atención de eventos.

### `interfaz/tema.py`

`TemaVisual` centraliza la paleta y configura los estilos de ttk. Importa `ttk`, `families` y `nametofont` para configurar controles y fuentes. Utiliza Inter cuando está disponible y Segoe UI como fuente alternativa. El diseño combina navegación azul oscuro, fondo claro, superficies blancas y estados acompañados de texto.

### `interfaz/componentes.py`

| Clase | Responsabilidad |
| --- | --- |
| `PanelDesplazable` | Compone un Canvas, un Frame y una barra vertical. Ajusta el ancho, administra el desplazamiento y mantiene visible el campo enfocado. |
| `TarjetaResumen` | Hereda de Frame y presenta un valor académico, su etiqueta y su contexto. |
| `TablaDatos` | Hereda de Frame y compone Treeview y barras de desplazamiento. Relaciona filas con objetos, aplica estados y presenta una acción en listas vacías. |
| `CampoFormulario` | Clase de datos que describe un campo y valida obligatoriedad, opciones, correo, fecha y rango numérico. |
| `Formulario` | Hereda de Toplevel y compone los controles según los campos recibidos. Muestra errores locales y conserva visibles los botones de guardar y cancelar. |

Importa `dataclass` para definir los datos de un campo, `date` para validar fechas, `math` para rechazar valores numéricos no finitos y Tkinter para construir controles. Las clases utilizan los colores de `TemaVisual`.

Los campos de varias líneas utilizan Text, las opciones utilizan Combobox de solo lectura y los demás datos utilizan Entry. La composición permite reutilizar el mismo diálogo en matrícula, tareas y evaluaciones. Las validaciones del formulario complementan las comprobaciones del servicio y del dominio.

### `interfaz/vistas.py`

`VistaAcademica` hereda de `ttk.Frame` y comparte el servicio, el panel desplazable y operaciones comunes de formulario y selección. Sus cuatro subclases especializan la presentación mediante herencia y composición.

| Clase | Presentación y acciones |
| --- | --- |
| `VistaEstudiantes` | Matrícula, asistencia mediante selector y tabla con estados. |
| `VistaTareas` | Tareas y entregas, selección de archivos y calificación con observaciones. |
| `VistaEvaluaciones` | Información de la práctica, resultados, respuestas y revisión manual. |

Importa fechas y rutas para presentar datos, los diálogos de Tkinter y los componentes reutilizables. Las vistas llaman a los métodos de `SistemaAcademico` para realizar las operaciones.

La respuesta de verdadero/falso se elige de una lista y la respuesta abierta permite varias líneas. La revisión muestra el texto del estudiante en un campo de lectura y valida el puntaje contra el máximo de la pregunta. Los estados se distinguen con texto y colores. Las tablas permiten desplazamiento y las vistas se recorren verticalmente cuando el contenido supera el alto disponible.

```mermaid
classDiagram
    Frame <|-- VistaAcademica
    VistaAcademica <|-- VistaInicio
    VistaAcademica <|-- VistaCursos
    VistaAcademica <|-- VistaDocentes
    VistaEstudiantes <|-- VistaDirectorioEstudiantes
    VistaAcademica <|-- VistaEstudiantes
    VistaAcademica <|-- VistaTareas
    VistaAcademica <|-- VistaEvaluaciones
    Toplevel <|-- Formulario
    Aplicacion --> TemaVisual
    Aplicacion *-- VistaAcademica
    VistaAcademica --> SistemaAcademico
    VistaAcademica --> TablaDatos
    VistaAcademica --> Formulario
    VistaInicio --> TarjetaResumen
    Formulario --> CampoFormulario
    Formulario *-- PanelDesplazable
```

## Cómo leer las importaciones y los tipos

```python
from gestion_academica.modelos.usuarios import Estudiante
from .actividades import Tarea
from ..modelos.academico import Curso
```

La primera ruta parte del paquete principal. Un punto representa el paquete actual. Dos puntos suben un nivel antes de buscar el módulo indicado.

`from __future__ import annotations` pospone la resolución de las anotaciones de tipos. Esto facilita referencias a clases definidas más adelante y a clases de otros módulos.

`TYPE_CHECKING` permite declarar dependencias para herramientas de análisis sin ejecutar esas importaciones normalmente. Junto con las anotaciones pospuestas, ayuda a evitar importaciones circulares.

`self` representa la instancia actual. `__init__` inicializa sus atributos. `super()` permite utilizar comportamiento heredado. `@property` ofrece acceso mediante un atributo calculado o de lectura. `@abstractmethod` define una operación obligatoria en subclases concretas.

Las anotaciones como `nota: float` y `-> None` documentan tipos esperados. Los métodos implementan las validaciones que necesita el proceso académico.

## Diagrama de relaciones principales

```mermaid
classDiagram
    Usuario <|-- Administrador
    Usuario <|-- Docente
    Usuario <|-- Estudiante
    Pregunta <|-- PreguntaVerdaderoFalso
    Pregunta <|-- PreguntaRespuestaCorta
    Pregunta <|-- PreguntaOpcionMultiple
    Pregunta <|-- PreguntaAbierta
    Curso "1" *-- "0..*" UnidadTematica
    UnidadTematica "1" *-- "0..*" SesionClase
    Curso "0..*" --> "0..1" Docente
    Curso "0..*" -- "0..*" Estudiante
    SesionClase --> Asistencia
    Asistencia --> Estudiante
    SesionClase --> MaterialDidactico
    SesionClase --> Tarea
    SesionClase --> Examen
    Tarea --> EntregaTarea
    EntregaTarea --> Estudiante
    Examen --> Pregunta
    Examen --> RendicionExamen
    RendicionExamen --> Estudiante
    RendicionExamen *-- RespuestaEstudiante
    RespuestaEstudiante --> Pregunta
    Aplicacion --> SistemaAcademico
    SistemaAcademico --> Administrador
    SistemaAcademico --> Docente
    SistemaAcademico --> Curso
```

Las multiplicidades de la estructura reflejan que un curso recién construido puede empezar sin unidades o estudiantes. Los métodos permiten agregar sus componentes posteriormente.

## Ejemplo del servicio sin interfaz

```python
from gestion_academica.servicios.sistema_academico import SistemaAcademico

sistema = SistemaAcademico.con_datos_ejemplo()
estudiante = sistema.matricular_estudiante(
    "EST02", "Lucía", "Pérez", "lucia@example.com", "clave", "B"
)
sistema.registrar_asistencia(estudiante, "PRESENTE")
rendicion = sistema.responder_examen(
    "EST02", ["verdadero", "class", "Una clase hereda de otra."]
)
sistema.revisar_respuesta_abierta(rendicion, 8)
print(rendicion.nota_final)  # 18.0
```

El ejemplo utiliza instancias y métodos del mismo servicio que utiliza la ventana. La corrección automática sigue delegándose en las preguntas del modelo.

## Validación y pruebas

```bash
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
python -m gestion_academica --demo
```

Las pruebas verifican datos iniciales, encapsulamiento de colecciones, matrícula, rechazo de duplicados, selección de curso, entrega y calificación, rechazo de operaciones entre cursos y revisión de exámenes. También comprueban que los intentos inválidos conservan el estado anterior.

En la interfaz se verifica además navegación, búsquedas, fichas, formularios y adaptación a pantallas de escritorio y móviles. Las pruebas de API verifican los casos de uso y archivos contra bases temporales.

## Criterios para agregar funcionalidades

1. Identificar qué entidad conserva los datos y qué comportamiento le corresponde.
2. Implementar sus reglas en el modelo y utilizar el servicio para coordinar operaciones entre entidades.
3. Agregar controles y eventos en la interfaz que llamen a esos métodos.
4. Verificar el caso exitoso, las entradas inválidas y la consistencia del estado.
5. Actualizar esta guía y el README para que describan la versión implementada.

Las ampliaciones persistentes se integran en los repositorios correspondientes y se verifican mediante una recarga completa. El acceso por roles utiliza `ServicioAutenticacion` y `PoliticaAcceso`, que se describen más adelante.

## Persistencia y datos de ejemplo

### `modelos/credencial.py`

`Credencial` encapsula un hash PBKDF2-HMAC-SHA256 de 210000 iteraciones y una sal aleatoria de 16 bytes. `verificar()` compara el resultado con `hmac.compare_digest()`. `desde_hash()` restaura una credencial guardada sin volver a derivarla. `Usuario` compone una credencial y conserva las operaciones `autenticar()` y `cambiar_contrasenia()`.

### `persistencia/conexion.py`

`BaseDatos` localiza `datos/aula.db` desde el proyecto, crea el esquema y proporciona conexiones con claves foráneas activadas. El administrador de contexto confirma o revierte la transacción y cierra la conexión. Importa `sqlite3`, `Path` y `contextmanager` de la biblioteca estándar.

### `persistencia/repositorios.py`

| Clase | Mapeo de objetos |
| --- | --- |
| `RepositorioUsuarios` | Usuarios, sus roles y hashes de credenciales. |
| `RepositorioAcademico` | Cursos, matrículas, unidades y sesiones. |
| `RepositorioActividades` | Asistencias, materiales, tareas y entregas. |
| `RepositorioEvaluaciones` | Exámenes, cuatro tipos de pregunta, intentos, respuestas y revisión manual. |
| `RepositorioSistema` | Coordina la carga y el guardado transaccional del estado completo. |

Las clases importan los modelos, fechas, `json` para opciones de preguntas y `sqlite3` para tratar errores. Las tablas guardan relaciones mediante claves foráneas. Los repositorios reconstruyen una instancia por usuario y pregunta y reutilizan esas referencias al reconstruir asociaciones. La hidratación de fechas y estados utiliza los atributos internos de las entidades dentro de esta capa.

Cada operación guarda el estado completo dentro de `BEGIN IMMEDIATE`. Un número de revisión impide que una ventana con datos antiguos sobrescriba un guardado posterior. El diseño está orientado a una aplicación administrativa local con un único usuario activo.

### `servicios/transacciones.py`

`EstadoObjetos` captura el estado de las entidades conservando las referencias originales. El decorador `operacion_persistente` ejecuta el caso de uso y solicita el guardado antes de devolver su resultado. Si falla, restaura las entidades, incluidas las que ya estaban referenciadas por una vista. SQLite revierte los registros de la transacción fallida. Importa `deepcopy` y `wraps`.

Las operaciones son síncronas. Una operación correcta conserva las instancias que usan las pantallas. El servicio en memoria de las pruebas utiliza las mismas operaciones con persistencia desactivada.

### `servicios/datos_ejemplo.py`

`GeneradorDatosEjemplo` crea un administrador, 100 estudiantes de tercero en cinco secciones, 10 docentes y 10 cursos. Las matrículas se distribuyen de forma determinista en cuatro cursos por estudiante y 40 estudiantes por curso. Utiliza nombres ficticios y correos `example.com`.

Cada curso contiene una unidad y dos sesiones. La primera sesión tiene un material de referencia, dos tareas y un examen contextualizado de cuatro preguntas. El escenario incorpora 400 asistencias, 120 entregas y 50 intentos de examen, con calificaciones y revisiones variadas. Los archivos referenciados son ficticios.

La carga inicial se confirma en una única transacción. Las aperturas posteriores recuperan la base existente y conservan las modificaciones. El estado de la base actúa como indicador de inicialización.

### Esquema relacional

```mermaid
erDiagram
    USUARIOS ||--o{ CURSOS : imparte
    USUARIOS ||--o{ MATRICULAS : estudiante
    CURSOS ||--o{ MATRICULAS : recibe
    CURSOS ||--o{ UNIDADES : contiene
    UNIDADES ||--o{ SESIONES : contiene
    SESIONES ||--o{ ASISTENCIAS : registra
    SESIONES ||--o{ MATERIALES : publica
    SESIONES ||--o{ TAREAS : propone
    TAREAS ||--o{ ENTREGAS : recibe
    USUARIOS ||--o{ ENTREGAS : realiza
    SESIONES ||--o{ EXAMENES : contiene
    EXAMENES ||--o{ PREGUNTAS : incluye
    EXAMENES ||--o{ RENDICIONES : recibe
    USUARIOS ||--o{ RENDICIONES : responde
    RENDICIONES ||--o{ RESPUESTAS : contiene
    PREGUNTAS ||--o{ RESPUESTAS : evalua
```

Las matrículas son únicas por curso y estudiante. Los códigos locales de unidades, sesiones y actividades son únicos dentro de su entidad contenedora. `estado` conserva la revisión, el curso seleccionado y los identificadores del administrador y docente predeterminado.

## Directorios y panel institucional

`interfaz/directorios.py` contiene `VistaInicio`, `VistaCursos`, `VistaDocentes` y `VistaDirectorioEstudiantes`. Todas utilizan el contexto compartido de `VistaAcademica`. El directorio de estudiantes hereda de `VistaEstudiantes` para reutilizar matrícula y asistencia y especializa la construcción de sus controles.

`VistaInicio` presenta totales globales, entregas por calificar y próximas actividades. `TarjetaCurso` compone los datos de la asignatura y una acción de selección. `AvatarIniciales` dibuja las iniciales de cada curso o persona mediante Canvas.

Los directorios permiten buscar por nombre o código. El de estudiantes agrega filtros por curso y sección. `FichaEstudiante` muestra sus matrículas y permite agregarlo al curso activo. El formulario de curso permite elegir un docente registrado. Las operaciones muestran el resultado del guardado en el pie de la ventana.

## Alcance de la versión actual

La aplicación guarda sus datos en SQLite y se abre como administración local. Las contraseñas se conservan mediante hash. El acceso a la ventana es directo y la duración del examen es informativa.

La interfaz permite seleccionar cualquier unidad, sesión y examen del curso activo. Los cursos iniciales tienen evaluaciones de su asignatura. Los cursos nuevos incluyen una práctica inicial sobre POO que puede ampliarse desde el modelo.

La guía PDF creada anteriormente describe una versión previa. Este Markdown y el README documentan la organización vigente.

## Guion breve para exponer

“Aula representa la gestión académica con objetos. Los modelos contienen entidades como Curso, Estudiante y Pregunta. SistemaAcademico coordina las operaciones entre ellas y la interfaz gráfica presenta los datos y solicita esas operaciones. La herencia comparte características, el encapsulamiento organiza el acceso al estado, la composición estructura cursos y sesiones, y el polimorfismo permite evaluar preguntas de distintos tipos mediante una operación común”.

## Interfaz web y API

### Flujo de una operación

1. Un componente React presenta los datos obtenidos de `/api/estado`.
2. El formulario envía JSON o un archivo junto con la revisión conocida de la base.
3. FastAPI valida los campos mediante los esquemas de Pydantic.
4. `ApiAcademica` carga el estado actual y comprueba la revisión y el curso indicado.
5. `SistemaAcademico` ejecuta el caso de uso con los objetos del modelo y los repositorios confirman la transacción.
6. `PresentacionAcademica` convierte las entidades a datos públicos y React actualiza la pantalla.

Las clases de POO conservan las reglas académicas. React utiliza componentes y estado para la presentación. La migración web reutiliza la misma base de datos, credenciales y operaciones persistentes.

### Archivos de Python

| Archivo | Clases y responsabilidad |
| --- | --- |
| `web/servidor.py` | Arranque de Uvicorn, puerto local, archivos compilados y apertura del navegador. |
| `web/api.py` | `ApiAcademica` coordina cada solicitud con un bloqueo local. `crear_app()` registra las rutas y sirve React desde el mismo origen. |
| `web/esquemas.py` | Modelos de Pydantic que heredan de `Operacion` y `Persona` para compartir validación de revisión, datos personales y campos comunes. |
| `web/presentacion.py` | `PresentacionAcademica` convierte usuarios, cursos, actividades y preguntas en datos JSON de lectura. |
| `web/archivos.py` | `AlmacenArchivos` guarda entregas con nombres únicos, valida tamaño y permite descargar únicamente archivos de su carpeta administrada. |

Las importaciones nuevas incluyen FastAPI para HTTP, Pydantic para validación, Uvicorn para servir el proceso y las utilidades estándar `RLock`, `Path`, `uuid4`, `socket`, `Timer` y `webbrowser`. El servicio y los modelos continúan utilizando Python sin depender de React.

El contexto de curso se establece en la instancia cargada para cada solicitud. Las peticiones se serializan con un bloqueo y verifican un número de revisión. Un estado desactualizado recibe HTTP 409. El navegador actualiza los datos y permite revisar el formulario antes de volver a guardarlo.

### Archivos de React

| Archivo | Responsabilidad |
| --- | --- |
| `frontend/src/main.jsx` | Monta React y carga la tipografía Inter y los estilos. |
| `frontend/src/App.jsx` | Estado de la aplicación, navegación por hash, curso activo, carga de datos y coordinación de formularios. |
| `frontend/src/screens.jsx` | Inicio, cursos, docentes, estudiantes, tareas, evaluaciones y ficha del estudiante. |
| `frontend/src/components.jsx` | Avatares, estados, selectores, búsqueda, paginación y diálogos accesibles reutilizables. |
| `frontend/src/formularios.jsx` | Define campos, opciones, destino HTTP y transformación de datos de cada formulario. |
| `frontend/src/api.js` | Solicitudes fetch, errores HTTP y formatos de fecha y número. |
| `frontend/src/styles.css` | Diseño institucional y adaptación a distintos anchos de pantalla. |

`useState` conserva selecciones y entradas. `useEffect` coordina la carga y escucha cambios de ruta. Las propiedades de los componentes permiten reutilizar tablas y formularios con distintos datos. Los componentes consultan el estado recibido de Python y solicitan cambios a través de la API.

Los paquetes npm incluyen React, React DOM, Lucide para iconos, Inter para tipografía local, Vite para desarrollo y compilación y Prettier para mantener legibles las fuentes. El archivo `package-lock.json` registra las versiones instaladas.

### Rutas HTTP

| Método y ruta | Caso de uso |
| --- | --- |
| `GET /api/estado` | Estado público de usuarios, cursos, actividades y resultados. |
| `GET /api/salud` | Disponibilidad de la aplicación. |
| `POST /api/docentes` | Registrar docente. |
| `POST /api/cursos` | Crear curso con docente. |
| `POST /api/estudiantes` | Registrar estudiante y primera matrícula. |
| `POST /api/matriculas` | Matricular estudiante existente. |
| `POST /api/asistencias` | Registrar asistencia en el curso indicado. |
| `POST /api/tareas` | Crear tarea de la sesión activa. |
| `POST /api/entregas` | Guardar archivo y registrar entrega mediante multipart. |
| `PATCH /api/entregas/calificacion` | Calificar entrega. |
| `POST /api/examenes/respuestas` | Registrar y corregir respuestas. |
| `PATCH /api/examenes/revision` | Revisar la respuesta abierta. |
| `GET /api/archivos` | Descargar una entrega guardada por la web. |

Los códigos de curso y registro se envían en JSON o en parámetros de consulta. Así se admiten códigos que contienen espacios u otros caracteres sin confundirlos con segmentos de ruta.

Las respuestas excluyen contraseñas, hashes y respuestas correctas. Las entregas ficticias o referencias antiguas se muestran como referencias de archivo. Las subidas nuevas se almacenan en `datos/entregas/` con límite de 25 MB y se limpian si falla la operación de registro. La API proporciona su documentación interactiva en `/docs`.

### Ejecución y alcance

`python sistema_educativo.py` inicia la API y sirve `frontend/dist` en el mismo puerto, abriendo el navegador. Las dependencias se instalan desde `requirements.txt` y `frontend/package-lock.json`. Las instrucciones completas están en el README.

La aplicación web se ejecuta localmente en `127.0.0.1` y requiere una sesión autenticada. Los permisos se verifican en el servidor. La duración de las evaluaciones es informativa. Un despliegue externo necesita HTTPS y configuración de servidor. Tkinter conserva el acceso directo de administración local.


## Ampliación completa: roles, planificación, reportes y recuperación

### Archivos nuevos y sus importaciones

| Archivo | Clases y responsabilidad | Importaciones principales |
| --- | --- | --- |
| `servicios/seguridad.py` | `ServicioAutenticacion` crea y revoca sesiones; `PoliticaAcceso` limita acciones por rol; `ErrorAcceso` comunica denegaciones. | `hashlib`, `secrets`, `time`, `BaseDatos` y los tres tipos de usuario. No importa FastAPI. |
| `servicios/evaluaciones.py` | `FabricaPreguntas` valida y construye una subclase de `Pregunta` a partir del contrato recibido. | `isfinite` y los cuatro tipos concretos de pregunta. |
| `servicios/reportes.py` | `ReporteAcademico` calcula filas desde la presentación autorizada; `ExportadorCSV` y `ExportadorPDF` exponen `exportar(columnas, filas)`. | `csv`, `BytesIO`, `StringIO`, `escape`; ReportLab se importa dentro del exportador PDF. |
| `servicios/respaldos.py` | `GestorRespaldos` produce y restaura archivos portables con integridad y copia previa. | `sqlite3`, `ZipFile`, `sha256`, `TemporaryDirectory`, `Path`, `uuid4` y `RepositorioSistema`. |
| `frontend/src/advanced.jsx` | Pantalla de acceso, selectores de contexto, editor de exámenes, gestión, reportes y respaldos. | Hooks React, iconos Lucide, componentes compartidos y cliente HTTP. |
| `tests/test_funciones_completas.py` | Verifica permisos, edición, varias sesiones, varias abiertas, informes y recuperación de archivos. | `unittest`, utilidades ZIP e infraestructura de pruebas de API. |

### Cambios en los archivos existentes

`usuarios.py` encapsula el estado `activo` y la actualización de datos personales. Una cuenta desactivada no se autentica. `academico.py` permite actualizar el curso y reasignar su docente; elimina la asociación anterior antes de crear la nueva. La desactivación conserva matrículas, entregas y rendiciones.

`conexion.py` migra de forma idempotente las tablas antiguas mediante `PRAGMA table_info` y `ALTER TABLE`, y crea `sesiones_acceso`. Esta tabla no se borra al guardar el grafo académico. `repositorios.py` guarda y reconstruye los indicadores activos junto con las entidades originales.

`SistemaAcademico` incorpora edición, activación, unidades, sesiones y evaluaciones personalizadas. El contexto de una solicitud contiene `curso`, `unidad_id`, `sesion_id` y `examen_id`. La API valida que cada identificador pertenezca a su padre. Ninguna selección de otra pestaña decide dónde se guarda una tarea.

`esquemas.py` valida los contratos antes del caso de uso. `api.py` identifica al usuario, aplica permisos, controla la revisión de datos y delega operaciones. `presentacion.py` devuelve el árbol completo de unidades y sesiones; filtra alumnos, entregas, asistencias y rendiciones según el usuario. Nunca devuelve hashes ni soluciones de preguntas.

`App.jsx` mantiene la sesión visual y la selección de contexto. `formularios.jsx` describe edición y revisión de todas las preguntas abiertas. `screens.jsx` adapta las acciones al rol. `styles.css` aporta las pantallas de acceso, planificación y administración; `api.js` conserva el cliente HTTP compartido.

### Matriz de permisos

| Acción | Administrador | Docente | Estudiante |
| --- | --- | --- | --- |
| Registrar/editar/desactivar usuarios y cursos | Sí | No | No |
| Cambiar docente y matricular | Sí | No | No |
| Crear unidades, sesiones, tareas y exámenes | Sí | Sus cursos | No |
| Registrar asistencia y calificar | Sí | Sus cursos | No |
| Entregar trabajos y responder evaluaciones | Sí, para demostración | No | Solo su identidad y cursos |
| Ver reportes y descargar entregas | Todos | Sus cursos | Solo sus datos |
| Descargar/restaurar respaldos | Sí | No | No |

Las cookies son HttpOnly y SameSite=Strict. El token aleatorio se almacena como SHA-256 en SQLite y vence a las ocho horas. Cada solicitud comprueba también que el usuario siga activo. La web rechaza escrituras con un origen externo. El uso local mantiene la cookie sin `Secure` para funcionar sobre HTTP; un despliegue público debe usar HTTPS y adaptar esta configuración.

### POO aplicada a las ampliaciones

- **Encapsulamiento:** `Usuario.actualizar`, `establecer_activo` y `Curso.actualizar` concentran los cambios válidos en la entidad.
- **Herencia y abstracción:** el editor crea los cuatro descendientes de `Pregunta`, cuya base abstracta exige `evaluar`.
- **Polimorfismo:** `RendicionExamen` evalúa sin conocer la subclase concreta; los dos exportadores comparten el método `exportar` y la API selecciona uno por formato (tipado por comportamiento).
- **Composición:** el curso crea unidades, las unidades crean sesiones y la sesión agrupa tareas y exámenes. La creación utiliza las mismas relaciones que la persistencia reconstruye.
- **Colaboración:** autenticación, permisos, dominio, informes y respaldos tienen clases separadas. React envía contratos; el servicio coordina entidades; el repositorio confirma una transacción.

React utiliza componentes funcionales y hooks, un paradigma habitual de esta biblioteca. La lógica académica y la persistencia permanecen orientadas a objetos en Python. El proyecto combina paradigmas por capa.

### Reportes y reglas de cálculo

Se usa el último registro de asistencia por estudiante y sesión. Una sesión sin asistencia no equivale a ausencia. Se usa la última entrega y la última rendición de cada actividad. El promedio de tareas incluye solo entregas calificadas; el de exámenes incluye los automáticos y los revisados completamente. Los puntos de cada examen se convierten proporcionalmente a la escala de 20. Un valor vacío significa que aún no hay notas válidas para promediar.

El CSV usa UTF-8 con BOM y protege las celdas textuales que podrían interpretarse como fórmulas. El PDF repite los encabezados de tabla y añade números de página. El informe se construye sobre el estado autorizado, por lo que una exportación respeta los mismos permisos que la pantalla.

### Respaldos y fallos

El ZIP contiene `aula.db`, los archivos de entregas realmente existentes y `manifiesto.json`. La copia SQLite se obtiene mediante la API de backup para leer un estado consistente. Las sesiones de acceso se eliminan de la copia.

La restauración limita el tamaño a 250 MB, rechaza rutas ajenas y nombres repetidos, verifica SHA-256, integridad SQLite, claves foráneas y la existencia de un administrador activo. Antes de sustituir datos guarda un ZIP en `datos/respaldos/`. Los archivos restaurados reciben nombres nuevos y sus referencias se actualizan. La sustitución de tablas ocurre en una transacción con comprobación de revisión; si falla, no se confirma el nuevo estado y se retiran las nuevas copias de archivos. Los archivos anteriores permanecen en el equipo.

### Rutas adicionales

| Método y ruta | Propósito |
| --- | --- |
| `POST /api/acceso`, `POST /api/salir` | Iniciar y cerrar sesión. |
| `PATCH /api/usuarios/{codigo}` | Actualizar datos personales. |
| `PATCH /api/cursos/{codigo}` | Renombrar y reasignar docente. |
| `PATCH /api/activacion/{tipo}/{codigo}` | Desactivar o reactivar usuario/curso. |
| `POST /api/unidades`, `POST /api/sesiones` | Ampliar la planificación del curso. |
| `POST /api/examenes` | Crear evaluación con preguntas personalizadas. |
| `GET /api/reportes?formato=json|csv|pdf` | Consultar o exportar el informe autorizado. |
| `GET /api/respaldos` | Descargar un respaldo ZIP. |
| `POST /api/respaldos/restaurar` | Validar y restaurar un respaldo. |

```mermaid
classDiagram
    Usuario <|-- Administrador
    Usuario <|-- Docente
    Usuario <|-- Estudiante
    Usuario *-- Credencial
    Curso *-- UnidadTematica
    UnidadTematica *-- SesionClase
    SesionClase o-- Examen
    Examen o-- Pregunta
    Pregunta <|-- PreguntaVerdaderoFalso
    Pregunta <|-- PreguntaRespuestaCorta
    Pregunta <|-- PreguntaOpcionMultiple
    Pregunta <|-- PreguntaAbierta
    SistemaAcademico --> FabricaPreguntas
    ApiAcademica --> ServicioAutenticacion
    ApiAcademica --> PoliticaAcceso
    ApiAcademica --> SistemaAcademico
    ApiAcademica --> ReporteAcademico
    ApiAcademica --> ExportadorCSV
    ApiAcademica --> ExportadorPDF
    ApiAcademica --> GestorRespaldos
    SistemaAcademico --> RepositorioSistema
    GestorRespaldos --> RepositorioSistema
```

### Recorrido recomendado para exponer

1. Iniciar `python sistema_educativo.py` e ingresar como `ADM001` con `AulaDemo2026`.
2. Explicar la jerarquía de usuarios, los 100 estudiantes, los 10 docentes y las matrículas.
3. En Gestión, editar un dato y demostrar que desactivar conserva el historial; reactivar después.
4. Abrir un curso, seleccionar una unidad y crear una sesión. Explicar composición.
5. Crear una evaluación con preguntas de distintos tipos. Explicar la fábrica y el polimorfismo de `evaluar`.
6. Ingresar como un estudiante matriculado, adjuntar un archivo y responder el examen.
7. Ingresar como el docente del curso, calificar la entrega y revisar todas las abiertas.
8. Exportar un informe PDF/CSV y descargar un respaldo. Demostrar la restauración solamente con datos de práctica.
9. Mostrar las pruebas y explicar revisión optimista, transacciones y recuperación ante errores.
