# Guía para exponer la POO de todo el proyecto Aula

Fecha: 7 de diciembre de 2026.

Esta guía relaciona los conceptos de Programación Orientada a Objetos con archivos, clases y llamadas reales del proyecto. Los comentarios del código identificados con `POO:` sirven como puntos de apoyo durante la exposición. La [documentación completa](DOCUMENTACION_COMPLETA.md) contiene instalación, uso, API y esquema de datos.

## 1. Qué explicar al comenzar

> Aula representa una comunidad educativa mediante objetos. Un estudiante, un docente, un curso, una tarea y una pregunta tienen datos y comportamientos propios. Los servicios coordinan estos objetos; los repositorios los guardan en SQLite; la API los comunica con React. La lógica académica está orientada a objetos en Python y la interfaz web utiliza componentes funcionales.

Una **clase** define una estructura y sus operaciones. Un **objeto** es una instancia concreta de esa clase. Un **atributo** conserva un dato o referencia; un **método** define una operación. `self` representa la instancia que recibe la llamada.

Por ejemplo, `Estudiante` es una clase y el objeto creado para Ana es una instancia. `ana.entregar_tarea(tarea, archivo)` llama a un método de ese objeto y utiliza otra instancia, `tarea`, como colaboradora.

## 2. Los conceptos principales y su ubicación

| Concepto | Evidencia real | Qué significa aquí |
| --- | --- | --- |
| Clases e instancias | `Estudiante(...)`, `Curso(...)`, `EntregaTarea(...)` | Crear entidades concretas con su propio estado. |
| Encapsulamiento | `EntregaTarea.calificar()`, `Usuario.cambiar_contrasenia()`, propiedades | Modificar el estado a través de operaciones que protegen reglas. |
| Herencia | `Docente(Usuario)`, `Estudiante(Usuario)`, `Administrador(Usuario)` | Compartir identidad y autenticación, añadiendo responsabilidades por rol. |
| Abstracción | `Pregunta(ABC)` y `@abstractmethod evaluar()` | Exigir un contrato común a los tipos concretos de pregunta. |
| Sobrescritura | Cada subclase de `Pregunta` implementa `evaluar()` | Sustituir la implementación del método heredado. |
| Polimorfismo | `r.pregunta.evaluar(r.respuesta_texto)` | Ejecutar la regla correspondiente al tipo real de pregunta. |
| Composición | `Usuario` contiene una `Credencial`; curso crea unidades; unidad crea sesiones | Construir objetos complejos a partir de otros objetos propios. |
| Asociación | Curso-docente, curso-estudiante, entrega-tarea-estudiante | Relacionar objetos con identidad propia. |
| Agregación | `Examen.agregar_pregunta(pregunta)` | Incorporar un objeto recibido a una colección; este método no lo construye. |
| Inyección de dependencias | `SistemaAcademico(administrador, docente)` | Recibir colaboradores en lugar de crearlos obligatoriamente dentro del servicio. |
| Contrato por comportamiento | `ExportadorCSV.exportar()` y `ExportadorPDF.exportar()` | Usar distintos objetos con la misma operación sin exigir una clase base común. |

Las relaciones de composición describen la propiedad conceptual y la construcción de las partes. Python no impide conservar referencias externas a una unidad o sesión ni garantiza destruirlas inmediatamente al borrar una referencia al curso.

## 3. Usuarios: herencia, inicialización y colaboración

Archivo: [usuarios.py](../gestion_academica/modelos/usuarios.py).

```python
class Docente(Usuario):
    def __init__(self, codigo_institucional, nombre, apellido, correo, contrasenia,
                 especialidad: str):
        # Herencia: inicializar los datos que define la clase base.
        super().__init__(codigo_institucional, nombre, apellido, correo, contrasenia)
        self._especialidad = especialidad
```

`Docente`, `Estudiante` y `Administrador` reutilizan código, nombre, apellido, correo, credencial y autenticación de `Usuario`. Cada rol añade su estado y operaciones: el docente crea actividades, el estudiante entrega trabajos y rinde exámenes, y el administrador registra y relaciona entidades.

`super()` busca la implementación siguiente según el orden de resolución de métodos. En esta jerarquía sencilla ejecuta el constructor de `Usuario`. `__init__` inicializa el objeto ya creado; en la exposición puede llamarse constructor de forma habitual, aclarando que técnicamente la creación corresponde a `__new__`.

`Usuario` hereda de `ABC`, pero no declara métodos abstractos. Por ello se puede instanciar y conviene presentarla como clase base común. La abstracción que Python exige implementar está en `Pregunta`.

El método `Usuario.actualizar()` utiliza `isinstance` para elegir si modifica especialidad o sección. Es una comprobación explícita de tipos; no es un ejemplo de sobrescritura entre los roles.

### El usuario y su credencial

Archivo: [credencial.py](../gestion_academica/modelos/credencial.py).

`Usuario` contiene un objeto `Credencial` y le delega la comprobación de la contraseña. Esto muestra composición y separación de responsabilidades: el usuario conoce su identidad; la credencial encapsula la derivación y comparación del hash.

`Credencial.desde_hash()` es un constructor alternativo de clase: reconstruye el objeto desde su representación persistida sin volver a derivar la contraseña. `@classmethod` recibe la clase en `cls`; no recibe una instancia en `self`.

## 4. Encapsulamiento: estado y reglas de negocio

Archivo: [actividades.py](../gestion_academica/modelos/actividades.py).

```python
def calificar(self, nota: float, observaciones: str = "") -> None:
    # El objeto valida antes de modificar su estado.
    if not 0 <= nota <= 20:
        raise ValueError("Nota fuera de rango (0-20)")
    self._nota = nota
    self._observaciones = observaciones
    self._estado_entrega = "CALIFICADA"
```

No se trata únicamente de colocar un guion bajo al atributo. El ejemplo importante es que `calificar()` reúne la regla y la transición de estado. `enviar()` registra la fecha, determina si la entrega es tardía y la incorpora a su tarea.

En Python, `_nota` señala uso interno por convención; no impone privacidad absoluta. Una propiedad sin setter evita la asignación normal a esa propiedad, pero no vuelve inaccesible el atributo interno. Los repositorios y algunos servicios acceden deliberadamente a esos atributos para reconstruir o coordinar el estado.

Las propiedades de colecciones, como `Curso.estudiantes`, devuelven `list(self._estudiantes)`. Esto protege la lista interna frente a operaciones como `clear()` sobre el resultado. Es una copia superficial: los estudiantes contenidos mantienen su identidad y pueden seguir cambiando mediante sus métodos.

### Entidades de este archivo

| Clase | Qué explicar |
| --- | --- |
| `Asistencia` | Asocia un estudiante con fecha y estado. |
| `MaterialDidactico` | Reúne los datos de un recurso y su referencia de archivo. |
| `Tarea` | Mantiene instrucciones, fecha límite y entregas recibidas. |
| `EntregaTarea` | Relaciona estudiante y tarea; administra envío, nota y observaciones. |

## 5. Cursos: composición y asociaciones

Archivo: [academico.py](../gestion_academica/modelos/academico.py).

```python
def agregar_unidad(self, id_unidad: str, titulo: str) -> UnidadTematica:
    unidad = UnidadTematica(id_unidad, titulo, len(self._unidades) + 1)
    self._unidades.append(unidad)
    return unidad
```

El curso construye su unidad y la conserva. `UnidadTematica.agregar_sesion()` hace lo mismo con `SesionClase`. Son ejemplos directos de composición.

En cambio, al matricular un estudiante se recibe un objeto existente y se establecen referencias entre él y el curso. Lo mismo sucede al asignar un docente. Son asociaciones; el profesor o alumno puede existir sin ese curso concreto.

`Curso._set_docente()` mantiene ambos extremos de la asociación: retira el curso del docente anterior y lo incorpora al nuevo. El objetivo es conservar la coherencia del grafo de objetos.

```mermaid
classDiagram
    Usuario <|-- Docente
    Usuario <|-- Estudiante
    Usuario <|-- Administrador
    Usuario *-- Credencial : contiene
    Curso *-- UnidadTematica : crea
    UnidadTematica *-- SesionClase : crea
    Docente "0..1" -- "0..*" Curso : imparte
    Estudiante "0..*" -- "0..*" Curso : matricula
    EntregaTarea --> Estudiante
    EntregaTarea --> Tarea
```

## 6. Preguntas: abstracción y polimorfismo

Archivo: [preguntas.py](../gestion_academica/modelos/preguntas.py).

```python
class Pregunta(ABC):
    @abstractmethod
    def evaluar(self, respuesta: str) -> float:
        """Devuelve el puntaje obtenido para la respuesta dada."""
```

El fragmento muestra el contrato; la clase también tiene inicialización, atributos y propiedades. `@abstractmethod` impide instanciar `Pregunta` o una subclase que no implemente el método pendiente.

| Subclase | Implementación de `evaluar()` |
| --- | --- |
| `PreguntaVerdaderoFalso` | Interpreta la respuesta y la compara con un valor lógico. |
| `PreguntaRespuestaCorta` | Compara texto ignorando mayúsculas y minúsculas. |
| `PreguntaOpcionMultiple` | Compara la opción seleccionada con la correcta. |
| `PreguntaAbierta` | Devuelve inicialmente cero y solicita revisión manual. |

Todas **sobrescriben** `evaluar()`. La abierta también sobrescribe `requiere_revision_manual()`.

Archivo que utiliza ese polimorfismo: [modelos/evaluaciones.py](../gestion_academica/modelos/evaluaciones.py).

```python
for r in self._respuestas:
    if not r.pregunta.requiere_revision_manual():
        r._set_puntaje(r.pregunta.evaluar(r.respuesta_texto))
```

La llamada no contiene una cadena de condiciones para preguntar si la respuesta es corta, múltiple o verdadero/falso. El objeto real de pregunta decide qué implementación ejecutar: esto es despacho polimórfico.

`Examen` acepta preguntas construidas fuera de él mediante `agregar_pregunta()`. `RendicionExamen`, por su parte, crea sus `RespuestaEstudiante` al responder. La rendición se asocia con un estudiante y un examen; cada respuesta se asocia con una pregunta.

## 7. Servicios: coordinar objetos con responsabilidades distintas

### `servicios/sistema_academico.py`

`SistemaAcademico` ofrece los casos de uso a las interfaces. Recibe un administrador y un docente por constructor; coordina usuarios, cursos, actividades y persistencia. Es un servicio de aplicación que actúa como punto de entrada para esas operaciones.

Ejemplo de colaboración al entregar una tarea:

1. La API identifica al usuario y comprueba permisos.
2. El servicio verifica que la tarea pertenezca a la sesión y el estudiante al curso.
3. `Estudiante.entregar_tarea()` crea una `EntregaTarea`.
4. `EntregaTarea.enviar()` aplica su regla de fecha y se registra en la tarea.
5. El decorador persistente solicita guardar el resultado.

La regla de calificación pertenece a la entrega; la pertenencia al curso se coordina en el servicio. Esto muestra distribución de responsabilidades, además de la mera existencia de clases.

### Los demás archivos de servicios

| Archivo | Clases y concepto que puedes defender |
| --- | --- |
| `evaluaciones.py` | `FabricaPreguntas` es una fábrica simple: valida una configuración y construye el subtipo adecuado. No implementa por sí sola la jerarquía del patrón Factory Method. |
| `seguridad.py` | `ServicioAutenticacion` agrupa el ciclo de vida de sesiones. `PoliticaAcceso` centraliza reglas según los tipos de usuario. `ErrorAcceso` hereda de `Exception`. |
| `reportes.py` | `ReporteAcademico` calcula datos; `ExportadorCSV` y `ExportadorPDF` se responsabilizan de formatos. Comparten el método `exportar()` sin clase base común. |
| `respaldos.py` | `GestorRespaldos` recibe un almacén y colabora con el repositorio; encapsula validación, copia y recuperación. |
| `transacciones.py` | `EstadoObjetos` captura y restaura el grafo preservando identidades. `operacion_persistente` es un decorador de funciones que utiliza ese objeto. |
| `datos_ejemplo.py` | `GeneradorDatosEjemplo` construye instancias y establece sus relaciones de forma reproducible. |

La fábrica elige qué objeto crear; el polimorfismo permite usar después ese objeto a través del contrato común. Son responsabilidades diferentes.

El decorador `@operacion_persistente` es una técnica del lenguaje basada en funciones. No se debe confundir con implementar necesariamente el patrón de diseño Decorator de objetos. Su colaboración con `EstadoObjetos` sí opera sobre un grafo de entidades.

### Polimorfismo sin herencia común en los reportes

La API selecciona una instancia `ExportadorCSV` o `ExportadorPDF` y ejecuta:

```python
exportador.exportar(informe.COLUMNAS, filas)
```

Ambas clases respetan la misma operación esperada. Esto es polimorfismo por comportamiento, conocido en Python como *duck typing*. No existe una clase abstracta `Exportador` en esta versión, así que no debe inventarse al presentar el diseño.

## 8. Persistencia: conservar objetos en una base relacional

| Archivo | Aplicación de POO |
| --- | --- |
| `persistencia/conexion.py` | `BaseDatos` encapsula ruta, esquema y conexiones. El administrador de contexto organiza la transacción; no es un pilar de POO por sí mismo. |
| `persistencia/repositorios.py` | Repositorios especializados traducen entidades a filas y reconstruyen objetos con sus relaciones. `RepositorioSistema` crea y utiliza los repositorios de cada área. |

`RepositorioUsuarios` reconstruye `Administrador`, `Docente` o `Estudiante` según el rol guardado. `RepositorioEvaluaciones` reconstruye los tipos concretos de pregunta. Así se conserva el comportamiento de cada objeto al volver a abrir el proyecto.

Los mapas de usuarios y preguntas reutilizan instancias. Si una entrega pertenece a Ana, su referencia apunta al mismo objeto de estudiante que se utiliza al reconstruir la matrícula. Esto se llama **identidad de objeto**; no debe confundirse con que dos objetos distintos tengan iguales atributos.

Los repositorios utilizan atributos internos para hidratar estados. La separación de capas organiza este acceso; no existe una prohibición técnica de Python que lo impida. SQLite almacena tablas y claves, no métodos ni objetos vivos.

`ConflictoRevision(ValueError)` muestra otra herencia: una excepción propia que permite distinguir las escrituras con datos desactualizados.

## 9. API: objetos de coordinación y contratos heredados

| Archivo | Evidencia |
| --- | --- |
| `web/api.py` | `ApiAcademica` conserva servicios y colaboradores. `crear_app()` construye la aplicación y registra funciones de ruta que utilizan esos objetos. |
| `web/esquemas.py` | `Operacion(BaseModel)`, `Persona(Operacion)` y sus descendientes comparten campos y validaciones mediante herencia. |
| `web/presentacion.py` | `PresentacionAcademica` recibe el almacén y transforma entidades en datos públicos según el usuario. |
| `web/archivos.py` | `AlmacenArchivos` encapsula carpeta, límites, nombres y operaciones de archivo. |
| `web/servidor.py` | Función de infraestructura para iniciar Uvicorn y el navegador; utiliza la aplicación construida con los colaboradores anteriores. |

`DocenteNuevo` es un contrato de entrada y `Docente` es una entidad. El primero valida los datos HTTP; el segundo representa al profesor y su comportamiento académico. No son clases intercambiables.

Los JSON, diccionarios y rutas HTTP no son automáticamente ejemplos de encapsulamiento o polimorfismo. Son medios para comunicar la presentación con los objetos del dominio.

## 10. Escritorio Tkinter: reutilización de clases visuales

| Archivo | Clases o relación |
| --- | --- |
| `interfaz/aplicacion.py` | `Aplicacion(tk.Tk)` hereda la ventana principal y coordina vistas y servicio. |
| `interfaz/vistas.py` | `VistaAcademica(ttk.Frame)` concentra contexto y operaciones comunes. `VistaEstudiantes`, `VistaTareas` y `VistaEvaluaciones` la especializan. |
| `interfaz/directorios.py` | `VistaInicio`, `VistaCursos` y `VistaDocentes` reutilizan la base; `VistaDirectorioEstudiantes(VistaEstudiantes)` especializa la gestión de alumnos. |
| `interfaz/componentes.py` | Paneles, tarjetas, tablas y formularios heredan widgets de Tkinter. `Formulario` compone controles. `CampoFormulario` reúne configuración y validación. |
| `interfaz/tema.py` | `TemaVisual` concentra la configuración de estilos en una responsabilidad propia. |

`@dataclass` genera métodos habituales de `CampoFormulario`, como `__init__`, pero sigue tratándose de una clase con instancias y un método de validación propio. El decorador reduce código repetitivo; no constituye un pilar adicional de POO.

La web y el escritorio reutilizan el servicio académico, aunque no tengan todas las mismas pantallas ni el mismo flujo de autenticación.

## 11. React y JavaScript: qué sí es POO y qué es composición de componentes

| Archivo | Qué explicar con precisión |
| --- | --- |
| `frontend/src/api.js` | `ErrorApi extends Error` es herencia real de clases en JavaScript; `super(message)` inicializa el error base y se añaden `status` y `campos`. |
| `frontend/src/App.jsx` | `App` es una función con hooks y estado; coordina la navegación y los casos de uso HTTP. |
| `frontend/src/components.jsx` | Formularios, selectores y diálogos se reutilizan mediante props y composición de componentes React. |
| `frontend/src/screens.jsx` | Funciones que presentan cursos, tareas y resultados; la evaluación polimórfica ocurre en Python. |
| `frontend/src/advanced.jsx` | `ExamBuilder` reúne datos; la fábrica Python construye las preguntas. Los demás componentes presentan acceso, gestión, reportes y respaldos. |
| `frontend/src/formularios.jsx` | Una función devuelve descriptores de configuración. No define subclases de las entidades del dominio. |
| `frontend/src/main.jsx` | Monta la aplicación React; es infraestructura de presentación. |
| `styles.css`, `index.html`, `vite.config.js` | Estilos, estructura inicial y compilación. No es necesario atribuirles principios de POO. |

Reutilizar `<DataForm />` o contener un componente dentro de otro se denomina composición en React. No demuestra por sí solo herencia de clases ni una relación de ciclo de vida como la de curso-unidad en el modelo Python.

## 12. Entradas, importaciones, pruebas y documentación

- `sistema_educativo.py` conserva las exportaciones y delega el arranque. No implementa una nueva entidad académica.
- `gestion_academica/__main__.py` selecciona web, escritorio o consola. Es código de arranque y coordinación.
- Los `__init__.py` organizan paquetes y exportaciones. Dividir archivos ayuda a modularizar; una carpeta no demuestra POO por sí sola.
- `demo.py` instancia usuarios, cursos y preguntas y permite mostrar su colaboración desde la terminal.
- Los archivos de `tests/` definen clases que heredan de `unittest.TestCase`; utilizan aserciones y utilidades de prueba heredadas para comprobar el comportamiento de los objetos.
- `docs/generar_guia_pdf.py` construye objetos de ReportLab para producir la guía; es una utilidad de documentación, no una regla académica.
- README, Markdown, requirements y manifiestos npm documentan o configuran el proyecto; no necesitan ser clases.

Las importaciones permiten utilizar clases de otros módulos. `TYPE_CHECKING` y las anotaciones pospuestas facilitan describir relaciones entre tipos evitando importaciones circulares en ejecución; son herramientas de organización y tipado, no herencia por sí mismas.

## 13. Recorrido recomendado para mostrar el código

1. **Instancias y herencia:** abrir `demo.py` y después `usuarios.py`. Mostrar una llamada `Estudiante(...)`, `class Estudiante(Usuario)` y `super()`.
2. **Encapsulamiento:** abrir `actividades.py` y mostrar cómo `calificar()` rechaza una nota inválida antes de cambiar la entrega.
3. **Composición y asociación:** mostrar `Curso.agregar_unidad()`, `UnidadTematica.agregar_sesion()` y la matrícula de un estudiante ya existente.
4. **Abstracción:** abrir `Pregunta` y explicar por qué no puede instanciarse directamente.
5. **Sobrescritura y polimorfismo:** comparar dos implementaciones de `evaluar()` y después la llamada en `calificar_automatico()`.
6. **Colaboración entre capas:** seguir una entrega desde `ApiAcademica` hasta `SistemaAcademico`, `Estudiante` y `EntregaTarea`.
7. **Persistencia:** mostrar cómo el repositorio reconstruye tipos e identidades a partir de SQLite.
8. **Reutilización adicional:** explicar exportadores, esquemas Pydantic, widgets Tkinter y `ErrorApi` en JavaScript.
9. **Límites de la afirmación:** terminar aclarando que React usa funciones y que el proyecto combina paradigmas por capa.

Para una demostración breve sin cambiar la base local:

```powershell
.\.venv\Scripts\python.exe sistema_educativo.py --demo
```

## 14. Preguntas que pueden hacer en la exposición

**¿Todos los roles usan polimorfismo?** Comparten herencia de `Usuario`, pero no sobrescriben un mismo método académico para todas sus operaciones. El ejemplo más claro de despacho polimórfico son las preguntas.

**¿Una lista de objetos es composición?** Depende de la propiedad conceptual y de cómo se crean y utilizan sus elementos. El proyecto permite distinguir las unidades que crea el curso de los estudiantes existentes que recibe al matricular.

**¿Los atributos con `_` son privados?** Son internos por convención. Las propiedades y métodos organizan su acceso, pero Python no impone privacidad absoluta.

**¿Hay sobrecarga de métodos?** No se utiliza sobrecarga por firma al estilo de Java. La evaluación muestra sobrescritura y despacho dinámico; no conviene llamarlos sobrecarga.

**¿Hay una interfaz Exportador?** Existe un contrato de comportamiento compartido, pero no una clase base abstracta con ese nombre.

**¿El sistema cumple todos los principios SOLID?** Hay separación de responsabilidades y ejemplos de colaboración y extensión. Eso no demuestra cumplimiento absoluto: hay comprobaciones explícitas por tipo y dependencias concretas. Es mejor justificar cada decisión observable que afirmar que todo cumple SOLID.

**¿Separar React de Python es POO?** Es una decisión de arquitectura por capas. Facilita reutilizar los objetos del dominio, pero no es por sí sola un pilar de POO.

## 15. Mapa de comentarios añadidos al código

Cada referencia apunta al comentario correspondiente en esta versión del archivo. Si el código cambia de posición, busca `POO:` o la frase del comentario.

| Archivo y ubicación | Qué identifica el comentario |
| --- | --- |
| [gestion_academica/modelos/usuarios.py:16](../gestion_academica/modelos/usuarios.py#L16) | POO: clase base común; ABC sin métodos abstractos no impide instanciar Usuario. |
| [gestion_academica/modelos/usuarios.py:27](../gestion_academica/modelos/usuarios.py#L27) | POO: composición; cada usuario contiene un objeto Credencial. |
| [gestion_academica/modelos/usuarios.py:41](../gestion_academica/modelos/usuarios.py#L41) | Selección por tipo explícito; aquí no hay sobrescritura polimórfica. |
| [gestion_academica/modelos/usuarios.py:61](../gestion_academica/modelos/usuarios.py#L61) | POO: propiedad de lectura; el atributo interno se modifica mediante métodos. |
| [gestion_academica/modelos/usuarios.py:74](../gestion_academica/modelos/usuarios.py#L74) | POO: herencia; Docente reutiliza la identidad y autenticación de Usuario. |
| [gestion_academica/modelos/usuarios.py:78](../gestion_academica/modelos/usuarios.py#L78) | POO: super() inicializa la parte heredada antes de añadir la especialidad. |
| [gestion_academica/modelos/usuarios.py:119](../gestion_academica/modelos/usuarios.py#L119) | POO: especialización de Usuario con grado, sección y comportamiento de entrega. |
| [gestion_academica/modelos/usuarios.py:132](../gestion_academica/modelos/usuarios.py#L132) | POO: colaboración; la entrega relaciona este estudiante (self) con la tarea. |
| [gestion_academica/modelos/usuarios.py:154](../gestion_academica/modelos/usuarios.py#L154) | POO: especialización de Usuario que coordina registros y asociaciones académicas. |
| [gestion_academica/modelos/credencial.py:7](../gestion_academica/modelos/credencial.py#L7) | POO: encapsula la creación y verificación del hash en una responsabilidad propia. |
| [gestion_academica/modelos/academico.py:13](../gestion_academica/modelos/academico.py#L13) | POO: entidad con identidad, estado y métodos para mantener sus relaciones. |
| [gestion_academica/modelos/academico.py:44](../gestion_academica/modelos/academico.py#L44) | POO: asociación bidireccional; curso y docente conservan referencias coherentes. |
| [gestion_academica/modelos/academico.py:63](../gestion_academica/modelos/academico.py#L63) | POO: copia superficial de la colección; los estudiantes siguen siendo los mismos objetos. |
| [gestion_academica/modelos/academico.py:79](../gestion_academica/modelos/academico.py#L79) | POO: composición; la unidad crea y conserva sus propias sesiones. |
| [gestion_academica/modelos/academico.py:95](../gestion_academica/modelos/academico.py#L95) | POO: reúne objetos de asistencia, materiales y actividades de una clase. |
| [gestion_academica/modelos/actividades.py:12](../gestion_academica/modelos/actividades.py#L12) | POO: asociación entre un estudiante y los datos de su asistencia. |
| [gestion_academica/modelos/actividades.py:31](../gestion_academica/modelos/actividades.py#L31) | POO: objeto que reúne los datos y la referencia de un recurso educativo. |
| [gestion_academica/modelos/actividades.py:53](../gestion_academica/modelos/actividades.py#L53) | POO: entidad responsable de sus instrucciones y colección de entregas. |
| [gestion_academica/modelos/actividades.py:78](../gestion_academica/modelos/actividades.py#L78) | POO: encapsula el estado de una entrega y sus asociaciones con tarea y estudiante. |
| [gestion_academica/modelos/actividades.py:98](../gestion_academica/modelos/actividades.py#L98) | POO: el objeto protege su regla de negocio antes de cambiar la nota. |
| [gestion_academica/modelos/preguntas.py:7](../gestion_academica/modelos/preguntas.py#L7) | POO: abstracción; todas las preguntas comparten datos y el contrato evaluar(). |
| [gestion_academica/modelos/preguntas.py:14](../gestion_academica/modelos/preguntas.py#L14) | POO: una subclase concreta debe implementar este método para instanciarse. |
| [gestion_academica/modelos/preguntas.py:31](../gestion_academica/modelos/preguntas.py#L31) | POO: herencia y sobrescritura de evaluar() para comparar un valor lógico. |
| [gestion_academica/modelos/preguntas.py:43](../gestion_academica/modelos/preguntas.py#L43) | POO: herencia y sobrescritura de evaluar() para comparar texto normalizado. |
| [gestion_academica/modelos/preguntas.py:55](../gestion_academica/modelos/preguntas.py#L55) | POO: herencia y sobrescritura de evaluar() para posponer la puntuación hasta la revisión manual. |
| [gestion_academica/modelos/preguntas.py:72](../gestion_academica/modelos/preguntas.py#L72) | POO: herencia y sobrescritura de evaluar() para comparar la opción seleccionada. |
| [gestion_academica/modelos/evaluaciones.py:13](../gestion_academica/modelos/evaluaciones.py#L13) | POO: agrega preguntas; acepta cualquier subclase que cumpla el contrato de Pregunta. |
| [gestion_academica/modelos/evaluaciones.py:41](../gestion_academica/modelos/evaluaciones.py#L41) | POO: asocia una pregunta con la respuesta y encapsula su puntaje. |
| [gestion_academica/modelos/evaluaciones.py:73](../gestion_academica/modelos/evaluaciones.py#L73) | POO: composición; la rendición crea y conserva sus objetos de respuesta. |
| [gestion_academica/modelos/evaluaciones.py:82](../gestion_academica/modelos/evaluaciones.py#L82) | POO: despacho polimórfico; el tipo real de pregunta decide cómo evaluar. |
| [gestion_academica/servicios/sistema_academico.py:18](../gestion_academica/servicios/sistema_academico.py#L18) | POO: servicio de aplicación; coordina entidades y delega sus reglas académicas. |
| [gestion_academica/servicios/sistema_academico.py:28](../gestion_academica/servicios/sistema_academico.py#L28) | POO: inyección por constructor; recibe colaboradores ya construidos. |
| [gestion_academica/servicios/sistema_academico.py:38](../gestion_academica/servicios/sistema_academico.py#L38) | POO: constructor alternativo; cls permite devolver un sistema inicializado. |
| [gestion_academica/servicios/evaluaciones.py:9](../gestion_academica/servicios/evaluaciones.py#L9) | POO: fábrica simple; construye subtipos de Pregunta a partir de una configuración. |
| [gestion_academica/servicios/seguridad.py:10](../gestion_academica/servicios/seguridad.py#L10) | POO: herencia de Exception para representar errores propios de autorización. |
| [gestion_academica/servicios/seguridad.py:17](../gestion_academica/servicios/seguridad.py#L17) | POO: encapsula el ciclo de vida de sesiones y colabora con BaseDatos y Usuario. |
| [gestion_academica/servicios/seguridad.py:54](../gestion_academica/servicios/seguridad.py#L54) | POO: concentra la política de roles; isinstance selecciona reglas por tipo explícito. |
| [gestion_academica/servicios/reportes.py:7](../gestion_academica/servicios/reportes.py#L7) | POO: separa el cálculo del informe de sus formatos de salida. |
| [gestion_academica/servicios/reportes.py:57](../gestion_academica/servicios/reportes.py#L57) | POO: contrato por comportamiento; exportar() también existe en ExportadorPDF. |
| [gestion_academica/servicios/reportes.py:70](../gestion_academica/servicios/reportes.py#L70) | POO: implementa el mismo contrato exportar() sin heredar de ExportadorCSV. |
| [gestion_academica/servicios/respaldos.py:27](../gestion_academica/servicios/respaldos.py#L27) | POO: recibe el almacén de archivos como colaborador y encapsula la recuperación. |
| [gestion_academica/servicios/transacciones.py:6](../gestion_academica/servicios/transacciones.py#L6) | POO: conserva identidad y estado del grafo de entidades para poder restaurarlo. |
| [gestion_academica/servicios/transacciones.py:43](../gestion_academica/servicios/transacciones.py#L43) | Decorador de funciones: añade persistencia y utiliza el objeto EstadoObjetos. |
| [gestion_academica/servicios/datos_ejemplo.py:10](../gestion_academica/servicios/datos_ejemplo.py#L10) | POO: construye instancias y enlaza sus asociaciones en un escenario reproducible. |
| [gestion_academica/persistencia/conexion.py:7](../gestion_academica/persistencia/conexion.py#L7) | POO: encapsula la ruta, el esquema y la apertura de conexiones SQLite. |
| [gestion_academica/persistencia/repositorios.py:17](../gestion_academica/persistencia/repositorios.py#L17) | POO: repositorio; traduce filas a los tipos concretos de Usuario y viceversa. |
| [gestion_academica/persistencia/repositorios.py:40](../gestion_academica/persistencia/repositorios.py#L40) | POO: reconstruye cursos y reutiliza las mismas instancias de usuario en sus relaciones. |
| [gestion_academica/persistencia/repositorios.py:86](../gestion_academica/persistencia/repositorios.py#L86) | POO: persiste entidades de actividades conservando sus asociaciones. |
| [gestion_academica/persistencia/repositorios.py:130](../gestion_academica/persistencia/repositorios.py#L130) | POO: reconstruye subtipos de Pregunta y las relaciones de exámenes y respuestas. |
| [gestion_academica/persistencia/repositorios.py:191](../gestion_academica/persistencia/repositorios.py#L191) | POO: excepción especializada que conserva el comportamiento base de ValueError. |
| [gestion_academica/persistencia/repositorios.py:204](../gestion_academica/persistencia/repositorios.py#L204) | POO: composición de colaboradores; el repositorio principal delega cada área. |
| [gestion_academica/web/esquemas.py:10](../gestion_academica/web/esquemas.py#L10) | POO: herencia de Pydantic para compartir validación y campos entre contratos. |
| [gestion_academica/web/esquemas.py:34](../gestion_academica/web/esquemas.py#L34) | POO: hereda los campos de Persona y añade la especialidad; no es la entidad Docente. |
| [gestion_academica/web/api.py:28](../gestion_academica/web/api.py#L28) | POO: fachada HTTP que coordina servicios, presentación y almacenamiento. |
| [gestion_academica/web/api.py:181](../gestion_academica/web/api.py#L181) | POO: polimorfismo por comportamiento; ambos objetos ofrecen exportar(). |
| [gestion_academica/web/presentacion.py:9](../gestion_academica/web/presentacion.py#L9) | POO: transforma entidades a datos públicos y utiliza un almacén recibido por constructor. |
| [gestion_academica/web/archivos.py:7](../gestion_academica/web/archivos.py#L7) | POO: encapsula la carpeta administrada y sus operaciones de archivos. |
| [gestion_academica/interfaz/aplicacion.py:16](../gestion_academica/interfaz/aplicacion.py#L16) | POO: herencia de la ventana Tk; coordina vistas y un servicio académico. |
| [gestion_academica/interfaz/vistas.py:13](../gestion_academica/interfaz/vistas.py#L13) | POO: clase base de vistas; reutiliza el contenedor y el acceso al servicio compartido. |
| [gestion_academica/interfaz/vistas.py:88](../gestion_academica/interfaz/vistas.py#L88) | POO: herencia y especialización de la vista común para trabajar con tareas. |
| [gestion_academica/interfaz/directorios.py:155](../gestion_academica/interfaz/directorios.py#L155) | POO: reutiliza la gestión de estudiantes y especializa su presentación como directorio. |
| [gestion_academica/interfaz/componentes.py:115](../gestion_academica/interfaz/componentes.py#L115) | POO: dataclass genera la inicialización; el objeto reúne datos y validación del campo. |
| [gestion_academica/interfaz/componentes.py:149](../gestion_academica/interfaz/componentes.py#L149) | POO: hereda un diálogo y compone controles reutilizables para sus campos. |
| [gestion_academica/interfaz/tema.py:6](../gestion_academica/interfaz/tema.py#L6) | POO: agrupa la configuración visual en una clase con una responsabilidad concreta. |
| [gestion_academica/demo.py:17](../gestion_academica/demo.py#L17) | POO: instanciación; cada llamada al constructor crea un usuario con identidad propia. |
| [frontend/src/api.js:1](../frontend/src/api.js#L1) | POO en JavaScript: herencia de Error y datos adicionales para errores de la API. |
| [frontend/src/App.jsx:94](../frontend/src/App.jsx#L94) | Componente funcional con hooks: presenta y coordina la POO ejecutada en Python. |
| [frontend/src/components.jsx:141](../frontend/src/components.jsx#L141) | Reutilización de componentes React por props; no es herencia entre clases. |
| [frontend/src/advanced.jsx:186](../frontend/src/advanced.jsx#L186) | El formulario envía datos; FabricaPreguntas construye los objetos en Python. |
| [frontend/src/formularios.jsx:31](../frontend/src/formularios.jsx#L31) | Descriptores de formularios: configuración funcional, no subclases del dominio. |
| [frontend/src/screens.jsx:772](../frontend/src/screens.jsx#L772) | La pantalla muestra resultados; el polimorfismo de evaluación reside en Python. |
