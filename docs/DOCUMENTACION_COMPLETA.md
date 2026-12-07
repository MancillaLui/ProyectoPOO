# Documentación completa de Aula

**Proyecto:** sistema de gestión académica para el curso de Programación Orientada a Objetos.

**Fecha de documentación:** 6 de diciembre de 2026.

**Repositorio:** [MancillaLui/ProyectoPOO](https://github.com/MancillaLui/ProyectoPOO).

Este documento reúne la instalación, el uso y la explicación técnica de la versión implementada. Se puede leer directamente en GitHub o abrir en un editor compatible con Markdown. Los diagramas utilizan Mermaid.

La [guía de exposición de POO](GUIA_EXPOSICION_POO.md) desarrolla cada concepto con ejemplos reales y enlaza los comentarios explicativos añadidos al código.

## Índice

1. [Descripción y alcance](#descripción-y-alcance)
2. [Instalación y ejecución](#instalación-y-ejecución)
3. [Manual de uso por rol](#manual-de-uso-por-rol)
4. [Arquitectura, carpetas, archivos y POO](#arquitectura-carpetas-archivos-y-poo)
5. [Contratos de la API y ejemplos](#contratos-de-la-api-y-ejemplos)
6. [Diccionario de la base de datos](#diccionario-de-la-base-de-datos)
7. [Pruebas y verificación](#pruebas-y-verificación)
8. [Mantenimiento y límites actuales](#mantenimiento-y-límites-actuales)
9. [Inventario de importaciones y clases de Python](#inventario-de-importaciones-y-clases-de-python)

## Descripción y alcance

Aula permite administrar una comunidad educativa mediante una interfaz web. React presenta las pantallas; FastAPI recibe las solicitudes; los objetos de Python representan las entidades académicas; los repositorios conservan sus relaciones en SQLite.

La carga inicial contiene un administrador, 100 estudiantes ficticios, 10 docentes, 10 cursos y 400 matrículas. Cada estudiante participa en cuatro cursos. Los ejemplos se generan una vez, cuando se crea la base de datos.

La versión web implementa:

- Inicio y cierre de sesión con permisos de administrador, docente y estudiante.
- Registro de estudiantes y docentes; creación de cursos y matrícula de estudiantes existentes.
- Edición de datos personales, cambio del docente de un curso y desactivación o reactivación sin borrar el historial.
- Selección de curso, unidad, sesión y evaluación; creación de unidades y sesiones.
- Registro y corrección de asistencia por sesión.
- Creación de tareas, subida de archivos y calificación de entregas.
- Creación de exámenes con cuatro tipos de pregunta y revisión de todas las respuestas abiertas.
- Reportes de asistencia, pendientes y notas, exportables a CSV y PDF.
- Respaldos ZIP de SQLite y archivos, con validación y copia previa al restaurar.

La lógica académica utiliza POO en Python. React utiliza componentes funcionales y hooks. SQLite es una base relacional; los repositorios traducen sus filas a objetos. El proyecto combina estos enfoques según la responsabilidad de cada capa.

## Instalación y ejecución

### 1. Requisitos

Instala **Python 3.11 o posterior**, Node.js compatible con Vite 7 (versión 20.19 o posterior de la rama 20, o cualquier versión a partir de 22.12) y Git si vas a clonar el repositorio. FastAPI, en la versión fijada por el proyecto, requiere Python 3.11 como mínimo. La versión comprobada utiliza Python 3.14 y Node.js 24.22. Necesitas conexión a Internet para descargar las dependencias la primera vez.

Abre **PowerShell** y comprueba que los comandos estén disponibles:

```powershell
python --version
node --version
npm.cmd --version
git --version
```

### 2. Descargar y abrir la carpeta

Si todavía no tienes el proyecto, ejecuta:

```powershell
git clone https://github.com/MancillaLui/ProyectoPOO.git
cd ProyectoPOO
```

También puedes descargar el ZIP desde GitHub, extraerlo y abrir una terminal dentro de la carpeta extraída. Si ya tienes el proyecto en tu equipo, abre directamente esa carpeta. Debes ver `sistema_educativo.py`, `requirements.txt` y la carpeta `frontend`.

### 3. Preparar Python y React — solo la primera vez

Ejecuta estos comandos **uno por uno** y espera a que termine cada uno:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

El primer comando crea el entorno de Python; el segundo instala la API y el generador de PDF. Los dos últimos instalan y compilan la interfaz React en `frontend/dist`. No necesitas activar el entorno virtual ni instalar SQLite por separado.

### 4. Arrancar la aplicación

Desde la raíz del proyecto, ejecuta:

```powershell
.\.venv\Scripts\python.exe sistema_educativo.py
```

Se abrirá el navegador en **[http://127.0.0.1:8000](http://127.0.0.1:8000)**. Si no se abre automáticamente, entra manualmente a esa dirección. Mantén la terminal abierta mientras utilices la aplicación.

React y la API funcionan desde el mismo servidor; para el uso normal basta con esta terminal. La primera apertura crea la base SQLite con 100 estudiantes y 10 docentes ficticios y puede tardar unos segundos. No tienes que importar una base de datos.

### 5. Iniciar sesión

| Rol | Código de ejemplo | Contraseña |
| --- | --- | --- |
| Administrador | `ADM001` | `AulaDemo2026` |
| Docente | `DOC001` | `AulaDemo2026` |
| Estudiante | `EST001` | `AulaDemo2026` |

Para explorar todas las funciones, entra como administrador. Los accesos pertenecen a la carga inicial; las cuentas creadas después utilizan la contraseña indicada al registrarlas.

### Volver a abrir y cerrar

En las siguientes ocasiones, abre PowerShell en la carpeta del proyecto y ejecuta únicamente:

```powershell
.\.venv\Scripts\python.exe sistema_educativo.py
```

Para detenerlo, pulsa **Ctrl+C** en la terminal. Los cambios guardados se conservan en `datos/aula.db`.

También puedes usar `python sistema_educativo.py`: el iniciador intenta reutilizar `.venv` cuando Python no encuentra FastAPI. El comando con la ruta explícita del entorno evita confusiones entre instalaciones de Python.

### Solución de problemas habituales

| Problema | Qué hacer |
| --- | --- |
| `python` no se reconoce o abre Microsoft Store | Instala Python con la opción de añadirlo al PATH y abre otra terminal. Si tienes el lanzador de Python, utiliza `py` para crear `.venv`. |
| `npm.cmd` o `node` no se reconoce | Instala Node.js y vuelve a abrir PowerShell. |
| No se encuentra `sistema_educativo.py` o `requirements.txt` | Cambia a la raíz del proyecto, donde están ambos archivos. |
| Falta FastAPI, Uvicorn o ReportLab | Repite `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` y arranca con el Python de `.venv`. |
| Aparece el aviso de preparar React o falta `frontend/dist` | Ejecuta `npm.cmd --prefix frontend ci` y después `npm.cmd --prefix frontend run build`. |
| El puerto 8000 está ocupado | Cierra la terminal del servidor anterior con Ctrl+C o utiliza el puerto alternativo indicado debajo. |
| La página deja de cargar | Comprueba que la terminal del servidor siga abierta y usa la dirección y el puerto que muestra. |
| No aparecen los últimos cambios de la interfaz | Ejecuta `npm.cmd --prefix frontend run build` y actualiza la página. Si cambió Python, reinicia también el servidor. |

Para utilizar otro puerto:

```powershell
.\.venv\Scripts\python.exe sistema_educativo.py --puerto 8001
```

En ese caso, abre [http://127.0.0.1:8001](http://127.0.0.1:8001). Para iniciar el servidor sin abrir una pestaña automáticamente:

```powershell
.\.venv\Scripts\python.exe sistema_educativo.py --sin-navegador
```

La navegación incluye Inicio, Cursos, Estudiantes, Docentes, Tareas, Evaluaciones y Reportes. El administrador también dispone de Gestión de registros y Respaldos. En Tareas y Evaluaciones puedes seleccionar el curso, la unidad y la sesión.

### Desarrollo de la interfaz

Para trabajar con recarga automática, inicia la API en una terminal y Vite en otra.

Terminal 1 — servidor Python:

```powershell
.\.venv\Scripts\python.exe sistema_educativo.py --sin-navegador
```

Terminal 2 — interfaz React:

```powershell
npm.cmd --prefix frontend run dev
```

Vite muestra la dirección de desarrollo y reenvía `/api` al servidor Python del puerto 8000. Después de cambiar el frontend, ejecuta `npm.cmd --prefix frontend run build` para actualizar la versión servida por Python.

### Interfaz de escritorio

La interfaz Tkinter está disponible con este comando.

```powershell
python sistema_educativo.py --escritorio
```

## Manual de uso por rol

### Administrador

1. Inicia sesión con `ADM001` y `AulaDemo2026` si utilizas los datos iniciales.
2. En **Docentes**, registra al profesor antes de asignarle un curso.
3. En **Cursos**, crea la asignatura, elige un docente y configura su primera unidad y sesión.
4. En **Estudiantes**, registra al alumno y su primera matrícula. Su ficha permite matricularlo en otros cursos del mismo grado.
5. En **Gestión de registros**, selecciona estudiantes, docentes o cursos. Busca por código o nombre y utiliza **Editar**, **Desactivar** o **Reactivar**.
6. En **Tareas** o **Evaluaciones**, selecciona el curso, la unidad y la sesión antes de crear actividades.
7. En **Reportes**, revisa la información y descarga CSV o PDF.
8. En **Respaldos**, descarga una copia portable o selecciona un ZIP válido para restaurarlo.

La desactivación conserva las matrículas, entregas y notas. Una cuenta desactivada no puede ingresar. Un curso desactivado no admite modificaciones de sus actividades y no aparece entre los cursos accesibles para alumnos o docentes. El administrador principal no puede desactivarse.

### Docente

1. Inicia sesión con un código como `DOC001` y la contraseña de demostración `AulaDemo2026`.
2. Consulta los cursos que tienes asignados y sus estudiantes.
3. Selecciona una unidad y sesión. Puedes crear otras unidades y sesiones, registrar asistencia y crear tareas o evaluaciones.
4. En una tarea, consulta las entregas y descarga los archivos realmente adjuntados. Utiliza **Calificar** o **Editar nota** para asignar una nota de 0 a 20 y observaciones.
5. En Evaluaciones, utiliza **Crear evaluación**. Define título, duración orientativa y preguntas con sus puntajes.
6. Revisa las respuestas abiertas y guarda el puntaje de cada una. La nota final se vuelve a calcular.
7. Exporta los reportes de tus cursos.

El docente no registra usuarios, no cambia matrículas ni restaura respaldos. Tampoco puede consultar o modificar actividades de cursos que no le pertenecen.

### Estudiante

1. Inicia sesión con un código como `EST001` y la contraseña de demostración `AulaDemo2026`.
2. Abre uno de tus cursos y selecciona la unidad y sesión correspondientes.
3. En **Tareas**, elige la actividad y utiliza **Entregar archivo**. El archivo debe tener contenido y no superar 25 MB.
4. En **Evaluaciones**, elige el examen y pulsa **Responder examen**. Completa todas las preguntas antes de enviar.
5. Consulta tus calificaciones y el estado de revisión. Las preguntas abiertas quedan pendientes hasta que el docente las corrija.
6. En **Reportes**, consulta y exporta únicamente tu información.

La API comprueba que el código enviado corresponda al estudiante autenticado. No basta con cambiar un campo de un formulario para actuar como otro alumno.

### Cómo crear y revisar una evaluación

| Tipo de pregunta | Configuración | Corrección |
| --- | --- | --- |
| Verdadero o falso | Enunciado, puntaje y valor correcto. | Automática. |
| Respuesta corta | Enunciado, puntaje y texto correcto. | Automática; ignora mayúsculas y minúsculas. |
| Opción múltiple | Enunciado, puntaje, al menos dos opciones diferentes y opción correcta. | Automática. |
| Abierta | Enunciado, puntaje y criterio de evaluación. | Manual. |

La suma de puntos depende de las preguntas configuradas. La nota mostrada en el examen conserva esa escala; el reporte normaliza los exámenes a 20 puntos para calcular el promedio. La duración indicada es informativa.

### Cómo leer un reporte

- La asistencia utiliza el último registro de cada estudiante y sesión; no tener registro no equivale a estar ausente.
- Las tareas utilizan la última entrega. Se distingue entre no entregar y entregar sin calificación.
- Los exámenes utilizan la última rendición. Si existen preguntas abiertas, se requiere revisión completa para incluir su nota en el promedio.
- Un promedio vacío significa que todavía no hay notas válidas para calcularlo.
- Los archivos exportados respetan el mismo alcance del usuario que la pantalla.

### Cómo respaldar y restaurar

El administrador descarga un ZIP con `aula.db`, archivos de entregas existentes y un manifiesto SHA-256. Las referencias ficticias de los ejemplos no se convierten en archivos reales.

Para restaurar, selecciona el ZIP y confirma en la pantalla que deseas reemplazar los datos actuales. El sistema valida el archivo y crea primero una copia en `datos/respaldos/`. Después restaura los registros y remapea las rutas de las entregas. Se cierran las sesiones; debes volver a ingresar con las credenciales existentes en el respaldo restaurado.

El límite del respaldo es 250 MB. Los archivos anteriores se conservan en el equipo. Las copias contienen información académica y hashes de credenciales; deben guardarse como datos privados del proyecto.

## Arquitectura, carpetas, archivos y POO

### Propósito

Aula es una aplicación web con una API Python y una interfaz React para representar la gestión académica mediante objetos. Permite trabajar con cursos, estudiantes, asistencia, tareas y evaluaciones personalizadas. React proporciona la presentación del navegador. La interfaz Tkinter también puede iniciarse con `--escritorio`.

Esta guía explica la estructura implementada y establece cómo incorporar nuevas funciones respetando sus responsabilidades. El proyecto contiene 19 clases académicas, la clase de credenciales, la clase de servicio `SistemaAcademico` y clases gráficas para la ventana, sus vistas y sus componentes.

### Organización de carpetas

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
│   ├── DOCUMENTACION_COMPLETA.md
│   ├── ARQUITECTURA_POO.md
│   └── generar_guia_pdf.py
├── tests/
│   ├── test_sistema_academico.py
│   ├── test_campos_formulario.py
│   ├── test_persistencia.py
│   ├── test_api_web.py
│   └── test_funciones_completas.py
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
    │   ├── seguridad.py
    │   ├── evaluaciones.py
    │   ├── reportes.py
    │   ├── respaldos.py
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

### Responsabilidades y dependencias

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

### Archivos de entrada y apoyo

#### `sistema_educativo.py`

Importa y expone las clases del modelo para conservar el acceso desde el módulo original. `__all__` enumera los nombres exportados al usar `import *`. También importa la función de demostración `main`.

Cuando se ejecuta directamente, el bloque `if __name__ == "__main__"` importa el iniciador del paquete con el alias `iniciar` y lo llama. Cuando otro módulo importa este archivo, puede utilizar sus clases sin abrir una ventana.

#### `gestion_academica/__main__.py`

Importa `ArgumentParser` de `argparse` para interpretar las opciones. Inicia la web por defecto, acepta `--escritorio` y `--demo`, y permite configurar el puerto y la apertura del navegador. Si FastAPI está instalado en `.venv`, delega el arranque en su intérprete.

```bash
python sistema_educativo.py
python -m gestion_academica
python -m gestion_academica --demo
```

#### Archivos `__init__.py`

Identifican los paquetes regulares de Python y contienen una descripción de su propósito. Cada módulo importa las clases que utiliza desde su ubicación correspondiente.

#### `demo.py`

Importa `date` y `timedelta` para las fechas, las clases de usuario, `Curso` y los cuatro tipos de pregunta. Su función `main()` crea usuarios, matrícula, una estructura académica, material, asistencia, una tarea y un examen.

Muestra instanciación, colaboración entre objetos y polimorfismo en la evaluación. Conserva el ejemplo original en consola.

#### `README.md` y `.gitignore`

El README presenta el proyecto y explica cómo ejecutarlo. `.gitignore` excluye cachés de Python, el entorno virtual y la base local del seguimiento habitual de Git.

### Modelos y conceptos de POO

#### `usuarios.py`

| Clase | Datos y operaciones principales |
| --- | --- |
| `Usuario` | Código, nombre, apellido, correo, credencial y estado activo. Autenticación, cambio de contraseña y representación con `__str__`. |
| `Administrador` | Nivel de acceso. Registro de usuarios, asignación de docente y matrícula. |
| `Docente` | Especialidad y cursos. Creación de tareas y exámenes, publicación de materiales y registro de asistencia. |
| `Estudiante` | Grado, sección y cursos. Consulta de cursos, entrega de tareas e inicio de rendiciones. |

**Importaciones.** `ABC` proporciona una base para diseñar abstracciones. `date` permite registrar fechas. Las clases de actividades y evaluaciones se importan para crear sus objetos. `Curso` y `SesionClase` aparecen bajo `TYPE_CHECKING` para las anotaciones.

**Herencia.** Los tres roles heredan de `Usuario`. `super().__init__()` inicializa los datos comunes antes de agregar los atributos específicos del rol.

**Encapsulamiento.** Los atributos `_nombre` y `_correo` se consultan mediante propiedades. Operaciones como `cambiar_contrasenia()` validan y modifican el estado. El prefijo `_` señala uso interno por convención de Python.

**Representación.** `__str__()` permite mostrar una instancia como `Ana Flores (EST01)`.

`Usuario` hereda de `ABC` y actualmente puede instanciarse porque carece de métodos con `@abstractmethod`. Funciona como clase base común. `Pregunta` proporciona el ejemplo de abstracción exigida por Python.

#### `academico.py`

| Clase | Responsabilidad |
| --- | --- |
| `Curso` | Asociar docente y estudiantes y crear unidades temáticas. |
| `UnidadTematica` | Guardar título y orden y crear sesiones. |
| `SesionClase` | Reunir fecha, tema, asistencias, materiales, tareas y exámenes. |

**Importaciones.** `date` representa fechas. `TYPE_CHECKING` permite referenciar usuarios y actividades para el análisis de tipos.

**Composición.** El curso crea sus unidades mediante `agregar_unidad()` y una unidad crea sus sesiones mediante `agregar_sesion()`. El diseño expresa que esas partes pertenecen a la estructura del curso.

**Asociación.** Los docentes y estudiantes se relacionan con cursos. Al matricular, el curso incorpora al estudiante y el estudiante incorpora al curso.

**Encapsulamiento.** Las propiedades de listas devuelven copias de las colecciones. Los objetos contenidos siguen siendo las mismas instancias, lo que permite consultar su estado actualizado.

#### `actividades.py`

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

#### `preguntas.py`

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

#### `evaluaciones.py`

| Clase | Responsabilidad |
| --- | --- |
| `Examen` | Contener preguntas y registrar rendiciones. |
| `RendicionExamen` | Representar un intento, registrar respuestas y calcular su nota. |
| `RespuestaEstudiante` | Relacionar una pregunta con el texto y el puntaje obtenido. |

**Importaciones.** `datetime` registra fecha y hora. `Pregunta` expresa el tipo compartido de las preguntas. `Estudiante` aparece bajo `TYPE_CHECKING`.

**Composición.** Una rendición crea sus objetos `RespuestaEstudiante` al responder.

**Polimorfismo.** La calificación automática delega en `pregunta.evaluar()`. Las preguntas abiertas se revisan mediante `calificar_manual()`, que verifica el rango permitido por la pregunta.

**Encapsulamiento.** El detalle del puntaje queda en cada respuesta. `calcular_nota_final()` suma los puntajes. El máximo depende de las preguntas configuradas, y los ejemplos actuales suman 20.

### La clase de servicio

#### `servicios/sistema_academico.py`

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

### La interfaz de escritorio

#### `interfaz/aplicacion.py`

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

#### `interfaz/tema.py`

`TemaVisual` centraliza la paleta y configura los estilos de ttk. Importa `ttk`, `families` y `nametofont` para configurar controles y fuentes. Utiliza Inter cuando está disponible y Segoe UI como fuente alternativa. El diseño combina navegación azul oscuro, fondo claro, superficies blancas y estados acompañados de texto.

#### `interfaz/componentes.py`

| Clase | Responsabilidad |
| --- | --- |
| `PanelDesplazable` | Compone un Canvas, un Frame y una barra vertical. Ajusta el ancho, administra el desplazamiento y mantiene visible el campo enfocado. |
| `TarjetaResumen` | Hereda de Frame y presenta un valor académico, su etiqueta y su contexto. |
| `TablaDatos` | Hereda de Frame y compone Treeview y barras de desplazamiento. Relaciona filas con objetos, aplica estados y presenta una acción en listas vacías. |
| `CampoFormulario` | Clase de datos que describe un campo y valida obligatoriedad, opciones, correo, fecha y rango numérico. |
| `Formulario` | Hereda de Toplevel y compone los controles según los campos recibidos. Muestra errores locales y conserva visibles los botones de guardar y cancelar. |

Importa `dataclass` para definir los datos de un campo, `date` para validar fechas, `math` para rechazar valores numéricos no finitos y Tkinter para construir controles. Las clases utilizan los colores de `TemaVisual`.

Los campos de varias líneas utilizan Text, las opciones utilizan Combobox de solo lectura y los demás datos utilizan Entry. La composición permite reutilizar el mismo diálogo en matrícula, tareas y evaluaciones. Las validaciones del formulario complementan las comprobaciones del servicio y del dominio.

#### `interfaz/vistas.py`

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

### Cómo leer las importaciones y los tipos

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

### Diagrama de relaciones principales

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

### Ejemplo del servicio sin interfaz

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

### Validación y pruebas

```bash
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
python -m gestion_academica --demo
```

Las pruebas verifican datos iniciales, encapsulamiento de colecciones, matrícula, rechazo de duplicados, selección de curso, entrega y calificación, rechazo de operaciones entre cursos y revisión de exámenes. También comprueban que los intentos inválidos conservan el estado anterior.

En la interfaz se verifica además navegación, búsquedas, fichas, formularios y adaptación a pantallas de escritorio y móviles. Las pruebas de API verifican los casos de uso y archivos contra bases temporales.

### Criterios para agregar funcionalidades

1. Identificar qué entidad conserva los datos y qué comportamiento le corresponde.
2. Implementar sus reglas en el modelo y utilizar el servicio para coordinar operaciones entre entidades.
3. Agregar controles y eventos en la interfaz que llamen a esos métodos.
4. Verificar el caso exitoso, las entradas inválidas y la consistencia del estado.
5. Actualizar esta guía y el README para que describan la versión implementada.

Las ampliaciones persistentes se integran en los repositorios correspondientes y se verifican mediante una recarga completa. El acceso por roles utiliza `ServicioAutenticacion` y `PoliticaAcceso`, que se describen más adelante.

### Persistencia y datos de ejemplo

#### `modelos/credencial.py`

`Credencial` encapsula un hash PBKDF2-HMAC-SHA256 de 210000 iteraciones y una sal aleatoria de 16 bytes. `verificar()` compara el resultado con `hmac.compare_digest()`. `desde_hash()` restaura una credencial guardada sin volver a derivarla. `Usuario` compone una credencial y conserva las operaciones `autenticar()` y `cambiar_contrasenia()`.

#### `persistencia/conexion.py`

`BaseDatos` localiza `datos/aula.db` desde el proyecto, crea el esquema y proporciona conexiones con claves foráneas activadas. El administrador de contexto confirma o revierte la transacción y cierra la conexión. Importa `sqlite3`, `Path` y `contextmanager` de la biblioteca estándar.

#### `persistencia/repositorios.py`

| Clase | Mapeo de objetos |
| --- | --- |
| `RepositorioUsuarios` | Usuarios, sus roles y hashes de credenciales. |
| `RepositorioAcademico` | Cursos, matrículas, unidades y sesiones. |
| `RepositorioActividades` | Asistencias, materiales, tareas y entregas. |
| `RepositorioEvaluaciones` | Exámenes, cuatro tipos de pregunta, intentos, respuestas y revisión manual. |
| `RepositorioSistema` | Coordina la carga y el guardado transaccional del estado completo. |

Las clases importan los modelos, fechas, `json` para opciones de preguntas y `sqlite3` para tratar errores. Las tablas guardan relaciones mediante claves foráneas. Los repositorios reconstruyen una instancia por usuario y pregunta y reutilizan esas referencias al reconstruir asociaciones. La hidratación de fechas y estados utiliza los atributos internos de las entidades dentro de esta capa.

Cada operación guarda el estado completo dentro de `BEGIN IMMEDIATE`. Un número de revisión impide que una ventana con datos antiguos sobrescriba un guardado posterior. El diseño está orientado al uso local y a un volumen reducido; la API identifica al usuario de cada solicitud y controla conflictos mediante revisiones.

#### `servicios/transacciones.py`

`EstadoObjetos` captura el estado de las entidades conservando las referencias originales. El decorador `operacion_persistente` ejecuta el caso de uso y solicita el guardado antes de devolver su resultado. Si falla, restaura las entidades, incluidas las que ya estaban referenciadas por una vista. SQLite revierte los registros de la transacción fallida. Importa `deepcopy` y `wraps`.

Las operaciones son síncronas. Una operación correcta conserva las instancias que usan las pantallas. El servicio en memoria de las pruebas utiliza las mismas operaciones con persistencia desactivada.

#### `servicios/datos_ejemplo.py`

`GeneradorDatosEjemplo` crea un administrador, 100 estudiantes de tercero en cinco secciones, 10 docentes y 10 cursos. Las matrículas se distribuyen de forma determinista en cuatro cursos por estudiante y 40 estudiantes por curso. Utiliza nombres ficticios y correos `example.com`.

Cada curso contiene una unidad y dos sesiones. La primera sesión tiene un material de referencia, dos tareas y un examen contextualizado de cuatro preguntas. El escenario incorpora 400 asistencias, 120 entregas y 50 intentos de examen, con calificaciones y revisiones variadas. Los archivos referenciados son ficticios.

La carga inicial se confirma en una única transacción. Las aperturas posteriores recuperan la base existente y conservan las modificaciones. El estado de la base actúa como indicador de inicialización.

#### Esquema relacional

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

### Directorios y panel institucional

`interfaz/directorios.py` contiene `VistaInicio`, `VistaCursos`, `VistaDocentes` y `VistaDirectorioEstudiantes`. Todas utilizan el contexto compartido de `VistaAcademica`. El directorio de estudiantes hereda de `VistaEstudiantes` para reutilizar matrícula y asistencia y especializa la construcción de sus controles.

`VistaInicio` presenta totales globales, entregas por calificar y próximas actividades. `TarjetaCurso` compone los datos de la asignatura y una acción de selección. `AvatarIniciales` dibuja las iniciales de cada curso o persona mediante Canvas.

Los directorios permiten buscar por nombre o código. El de estudiantes agrega filtros por curso y sección. `FichaEstudiante` muestra sus matrículas y permite agregarlo al curso activo. El formulario de curso permite elegir un docente registrado. Las operaciones muestran el resultado del guardado en el pie de la ventana.

### Alcance de la versión actual

La aplicación guarda sus datos en SQLite. La web exige iniciar sesión y aplica permisos por rol. La ventana Tkinter conserva el acceso directo de administración local. Las contraseñas se conservan mediante hash y la duración del examen es informativa.

La interfaz web permite seleccionar cualquier unidad, sesión y examen del curso activo. Los cursos iniciales tienen evaluaciones de su asignatura. Los cursos nuevos incluyen una práctica inicial sobre POO y permite crear evaluaciones adicionales desde la web.

La guía PDF fue actualizada para esta entrega; resume el material de exposición. Este Markdown ofrece el detalle técnico.

### Guion breve para exponer

“Aula representa la gestión académica con objetos. Los modelos contienen entidades como Curso, Estudiante y Pregunta. SistemaAcademico coordina las operaciones entre ellas y la interfaz gráfica presenta los datos y solicita esas operaciones. La herencia comparte características, el encapsulamiento organiza el acceso al estado, la composición estructura cursos y sesiones, y el polimorfismo permite evaluar preguntas de distintos tipos mediante una operación común”.

### Interfaz web y API

#### Flujo de una operación

1. Un componente React presenta los datos obtenidos de `/api/estado`.
2. El formulario envía JSON o un archivo junto con la revisión conocida de la base.
3. FastAPI valida los campos mediante los esquemas de Pydantic.
4. `ApiAcademica` carga el estado actual y comprueba la revisión y el curso indicado.
5. `SistemaAcademico` ejecuta el caso de uso con los objetos del modelo y los repositorios confirman la transacción.
6. `PresentacionAcademica` convierte las entidades a datos públicos y React actualiza la pantalla.

Las clases de POO conservan las reglas académicas. React utiliza componentes y estado para la presentación. La migración web reutiliza la misma base de datos, credenciales y operaciones persistentes.

#### Archivos de Python

| Archivo | Clases y responsabilidad |
| --- | --- |
| `web/servidor.py` | Arranque de Uvicorn, puerto local, archivos compilados y apertura del navegador. |
| `web/api.py` | `ApiAcademica` coordina cada solicitud con un bloqueo local. `crear_app()` registra las rutas y sirve React desde el mismo origen. |
| `web/esquemas.py` | Modelos de Pydantic que heredan de `Operacion` y `Persona` para compartir validación de revisión, datos personales y campos comunes. |
| `web/presentacion.py` | `PresentacionAcademica` convierte usuarios, cursos, actividades y preguntas en datos JSON de lectura. |
| `web/archivos.py` | `AlmacenArchivos` guarda entregas con nombres únicos, valida tamaño y permite descargar únicamente archivos de su carpeta administrada. |

Las importaciones nuevas incluyen FastAPI para HTTP, Pydantic para validación, Uvicorn para servir el proceso y las utilidades estándar `RLock`, `Path`, `uuid4`, `socket`, `Timer` y `webbrowser`. El servicio y los modelos continúan utilizando Python sin depender de React.

El contexto de curso se establece en la instancia cargada para cada solicitud. Las peticiones se serializan con un bloqueo y verifican un número de revisión. Un estado desactualizado recibe HTTP 409. El navegador actualiza los datos y permite revisar el formulario antes de volver a guardarlo.

#### Archivos de React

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

#### Rutas HTTP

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
| `PATCH /api/examenes/revision` | Revisar todas las respuestas abiertas de una rendición. |
| `GET /api/archivos` | Descargar una entrega guardada por la web. |

Las actividades reciben sus códigos en JSON o parámetros de consulta; las rutas de edición y activación también utilizan segmentos de URL. Para los códigos institucionales conviene emplear letras, números y guiones.

Las respuestas excluyen contraseñas, hashes y respuestas correctas. Las entregas ficticias o referencias antiguas se muestran como referencias de archivo. Las subidas nuevas se almacenan en `datos/entregas/` con límite de 25 MB y se limpian si falla la operación de registro. La API proporciona su documentación interactiva en `/docs`.

#### Ejecución y alcance

`python sistema_educativo.py` inicia la API y sirve `frontend/dist` en el mismo puerto, abriendo el navegador. Las dependencias se instalan desde `requirements.txt` y `frontend/package-lock.json`. Las instrucciones completas están en el README.

La aplicación web se ejecuta localmente en `127.0.0.1` y requiere una sesión autenticada. Los permisos se verifican en el servidor. La duración de las evaluaciones es informativa. Un despliegue externo necesita HTTPS y configuración de servidor. Tkinter conserva el acceso directo de administración local.


### Ampliación completa: roles, planificación, reportes y recuperación

#### Archivos nuevos y sus importaciones

| Archivo | Clases y responsabilidad | Importaciones principales |
| --- | --- | --- |
| `servicios/seguridad.py` | `ServicioAutenticacion` crea y revoca sesiones; `PoliticaAcceso` limita acciones por rol; `ErrorAcceso` comunica denegaciones. | `hashlib`, `secrets`, `time`, `BaseDatos` y los tres tipos de usuario. No importa FastAPI. |
| `servicios/evaluaciones.py` | `FabricaPreguntas` valida y construye una subclase de `Pregunta` a partir del contrato recibido. | `isfinite` y los cuatro tipos concretos de pregunta. |
| `servicios/reportes.py` | `ReporteAcademico` calcula filas desde la presentación autorizada; `ExportadorCSV` y `ExportadorPDF` exponen `exportar(columnas, filas)`. | `csv`, `BytesIO`, `StringIO`, `escape`; ReportLab se importa dentro del exportador PDF. |
| `servicios/respaldos.py` | `GestorRespaldos` produce y restaura archivos portables con integridad y copia previa. | `sqlite3`, `ZipFile`, `sha256`, `TemporaryDirectory`, `Path`, `uuid4` y `RepositorioSistema`. |
| `frontend/src/advanced.jsx` | Pantalla de acceso, selectores de contexto, editor de exámenes, gestión, reportes y respaldos. | Hooks React, iconos Lucide, componentes compartidos y cliente HTTP. |
| `tests/test_funciones_completas.py` | Verifica permisos, edición, varias sesiones, varias abiertas, informes y recuperación de archivos. | `unittest`, utilidades ZIP e infraestructura de pruebas de API. |

#### Cambios en los archivos existentes

`usuarios.py` encapsula el estado `activo` y la actualización de datos personales. Una cuenta desactivada no se autentica. `academico.py` permite actualizar el curso y reasignar su docente; elimina la asociación anterior antes de crear la nueva. La desactivación conserva matrículas, entregas y rendiciones.

`conexion.py` migra de forma idempotente las tablas antiguas mediante `PRAGMA table_info` y `ALTER TABLE`, y crea `sesiones_acceso`. Esta tabla no se borra al guardar el grafo académico. `repositorios.py` guarda y reconstruye los indicadores activos junto con las entidades originales.

`SistemaAcademico` incorpora edición, activación, unidades, sesiones y evaluaciones personalizadas. El contexto de una solicitud contiene `curso`, `unidad_id`, `sesion_id` y `examen_id`. La API valida que cada identificador pertenezca a su padre. Ninguna selección de otra pestaña decide dónde se guarda una tarea.

`esquemas.py` valida los contratos antes del caso de uso. `api.py` identifica al usuario, aplica permisos, controla la revisión de datos y delega operaciones. `presentacion.py` devuelve el árbol completo de unidades y sesiones; filtra alumnos, entregas, asistencias y rendiciones según el usuario. Nunca devuelve hashes ni soluciones de preguntas.

`App.jsx` mantiene la sesión visual y la selección de contexto. `formularios.jsx` describe edición y revisión de todas las preguntas abiertas. `screens.jsx` adapta las acciones al rol. `styles.css` aporta las pantallas de acceso, planificación y administración; `api.js` conserva el cliente HTTP compartido.

#### Matriz de permisos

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

#### POO aplicada a las ampliaciones

- **Encapsulamiento:** `Usuario.actualizar`, `establecer_activo` y `Curso.actualizar` concentran los cambios válidos en la entidad.
- **Herencia y abstracción:** el editor crea los cuatro descendientes de `Pregunta`, cuya base abstracta exige `evaluar`.
- **Polimorfismo:** `RendicionExamen` evalúa sin conocer la subclase concreta; los dos exportadores comparten el método `exportar` y la API selecciona uno por formato (tipado por comportamiento).
- **Composición:** el curso crea unidades, las unidades crean sesiones y la sesión agrupa tareas y exámenes. La creación utiliza las mismas relaciones que la persistencia reconstruye.
- **Colaboración:** autenticación, permisos, dominio, informes y respaldos tienen clases separadas. React envía contratos; el servicio coordina entidades; el repositorio confirma una transacción.

React utiliza componentes funcionales y hooks, un paradigma habitual de esta biblioteca. La lógica académica y la persistencia permanecen orientadas a objetos en Python. El proyecto combina paradigmas por capa.

#### Reportes y reglas de cálculo

Se usa el último registro de asistencia por estudiante y sesión. Una sesión sin asistencia no equivale a ausencia. Se usa la última entrega y la última rendición de cada actividad. El promedio de tareas incluye solo entregas calificadas; el de exámenes incluye los automáticos y los revisados completamente. Los puntos de cada examen se convierten proporcionalmente a la escala de 20. Un valor vacío significa que aún no hay notas válidas para promediar.

El CSV usa UTF-8 con BOM y protege las celdas textuales que podrían interpretarse como fórmulas. El PDF repite los encabezados de tabla y añade números de página. El informe se construye sobre el estado autorizado, por lo que una exportación respeta los mismos permisos que la pantalla.

#### Respaldos y fallos

El ZIP contiene `aula.db`, los archivos de entregas realmente existentes y `manifiesto.json`. La copia SQLite se obtiene mediante la API de backup para leer un estado consistente. Las sesiones de acceso se eliminan de la copia.

La restauración limita el tamaño a 250 MB, rechaza rutas ajenas y nombres repetidos, verifica SHA-256, integridad SQLite, claves foráneas y la existencia de un administrador activo. Antes de sustituir datos guarda un ZIP en `datos/respaldos/`. Los archivos restaurados reciben nombres nuevos y sus referencias se actualizan. La sustitución de tablas ocurre en una transacción con comprobación de revisión; si falla, no se confirma el nuevo estado y se retiran las nuevas copias de archivos. Los archivos anteriores permanecen en el equipo.

#### Rutas adicionales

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

#### Recorrido recomendado para exponer

1. Iniciar `python sistema_educativo.py` e ingresar como `ADM001` con `AulaDemo2026`.
2. Explicar la jerarquía de usuarios, los 100 estudiantes, los 10 docentes y las matrículas.
3. En Gestión, editar un dato y demostrar que desactivar conserva el historial; reactivar después.
4. Abrir un curso, seleccionar una unidad y crear una sesión. Explicar composición.
5. Crear una evaluación con preguntas de distintos tipos. Explicar la fábrica y el polimorfismo de `evaluar`.
6. Ingresar como un estudiante matriculado, adjuntar un archivo y responder el examen.
7. Ingresar como el docente del curso, calificar la entrega y revisar todas las abiertas.
8. Exportar un informe PDF/CSV y descargar un respaldo. Demostrar la restauración solamente con datos de práctica.
9. Mostrar las pruebas y explicar revisión optimista, transacciones y recuperación ante errores.

### Componentes de las funciones ampliadas en React

El archivo `frontend/src/advanced.jsx` importa `useState` y `useEffect`, iconos Lucide, `Dialog`, `Select`, `Empty` y las utilidades `solicitar`, `nombreCompleto` y `hoy`. Los componentes colaboran mediante propiedades y funciones de devolución de llamada.

| Componente | Estado e interacción |
| --- | --- |
| `Login` | Conserva error y estado de envío; solicita acceso y entrega el estado autorizado a `App`. |
| `ContextSelector` | Recibe el curso, unidad, sesión y examen seleccionados; notifica cambios y muestra las acciones permitidas al personal docente o administrador. |
| `ExamBuilder` | Mantiene la lista editable de preguntas, tipos, opciones y respuestas correctas; calcula el máximo y envía el contrato de creación. |
| `Management` | Selecciona estudiantes, docentes o cursos, filtra registros y solicita formularios de edición o activación. |
| `Reports` | Carga el informe al cambiar el curso o la revisión; ofrece enlaces de exportación CSV y PDF. |
| `Backups` | Conserva el archivo seleccionado, la confirmación y el estado de restauración; comunica el cierre de sesión al completar la recuperación. |

Los botones visibles se adaptan al rol para guiar al usuario. La API vuelve a comprobar cada permiso; la interfaz no es la autoridad de seguridad.

## Contratos de la API y ejemplos

La API se sirve en el mismo origen que React, por defecto `http://127.0.0.1:8000`. Su documentación interactiva está en `/docs`. Las rutas de `/api/` requieren sesión, salvo `/api/salud` y `/api/acceso`.

Los siguientes ejemplos utilizan PowerShell desde una terminal. Sustituye los identificadores por los que aparecen en tu estado actual. Los ejemplos que crean registros deben ejecutarse solo cuando quieras guardar esas actividades.

### Iniciar sesión y consultar el estado

```powershell
$aulaUrl = "http://127.0.0.1:8000"
$aulaAcceso = @{
    codigo = "ADM001"
    contrasenia = "AulaDemo2026"
} | ConvertTo-Json

Invoke-RestMethod -Method Post -Uri "$aulaUrl/api/acceso" `
    -ContentType "application/json" -Body $aulaAcceso -SessionVariable aulaSesion

$aulaEstado = Invoke-RestMethod -Uri "$aulaUrl/api/estado" -WebSession $aulaSesion
$aulaEstado.cursos | Select-Object codigo, nombre, grado, activo
```

`aulaSesion` conserva la cookie de autenticación. El token original es aleatorio y solo su hash se guarda en SQLite. La sesión caduca después de ocho horas.

El estado contiene `revision`, `curso_activo`, `usuario`, `administrador`, `estudiantes`, `docentes` y `cursos`. Cada curso incluye `detalle_unidades`; cada unidad contiene sesiones con sus tareas, asistencias y exámenes. Algunas claves resumidas del curso se conservan por compatibilidad.

### Revisión y contexto de las escrituras

Las operaciones académicas envían `revision` con el valor obtenido del estado más reciente. Para las actividades se indica el curso y, cuando corresponde, `unidad_id`, `sesion_id` y `examen_id`.

```json
{
  "revision": 1,
  "curso": "CODIGO_DEL_CURSO",
  "unidad_id": "U1",
  "sesion_id": "S1",
  "titulo": "Actividad de repaso",
  "descripcion": "Resolver y justificar los ejercicios propuestos.",
  "fecha_limite": "2026-12-20"
}
```

El ejemplo corresponde al cuerpo de `POST /api/tareas`; `revision: 1` y el código son ilustrativos. La API rechaza identificadores que no pertenecen a su curso, unidad o sesión. Las operaciones de registro de usuarios no necesitan contexto de actividad.

### Crear un examen personalizado

`POST /api/examenes` acepta el contexto académico y una lista de preguntas:

```json
{
  "revision": 1,
  "curso": "CODIGO_DEL_CURSO",
  "unidad_id": "U1",
  "sesion_id": "S1",
  "titulo": "Evaluación de POO",
  "duracion": 30,
  "preguntas": [
    {
      "tipo": "verdadero_falso",
      "enunciado": "Una clase permite crear objetos.",
      "puntaje": 5,
      "correcta": "Verdadero"
    },
    {
      "tipo": "abierta",
      "enunciado": "Explica la composición con un ejemplo del proyecto.",
      "puntaje": 15,
      "criterio": "Explicar la pertenencia entre curso, unidad y sesión."
    }
  ]
}
```

La duración admitida va de 1 a 600 minutos; cada examen admite de 1 a 100 preguntas; cada pregunta tiene un puntaje positivo de hasta 100. En opción múltiple se admiten hasta 20 opciones y la respuesta correcta debe pertenecer a ellas.

### Enviar respuestas y revisar abiertas

`POST /api/examenes/respuestas` recibe `revision`, contexto, `estudiante` y `respuestas`. El orden de las respuestas corresponde al orden de las preguntas del examen. Para el ejemplo anterior:

```json
{
  "revision": 2,
  "curso": "CODIGO_DEL_CURSO",
  "unidad_id": "U1",
  "sesion_id": "S1",
  "examen_id": "E2",
  "estudiante": "EST001",
  "respuestas": ["Verdadero", "El curso crea sus unidades y cada unidad crea sus sesiones."]
}
```

La revisión utiliza `PATCH /api/examenes/revision` y debe calificar todas las preguntas abiertas de la rendición:

```json
{
  "revision": 3,
  "curso": "CODIGO_DEL_CURSO",
  "unidad_id": "U1",
  "sesion_id": "S1",
  "examen_id": "E2",
  "rendicion": "RE-1",
  "puntajes": {"P2": 13}
}
```

Los identificadores del examen, rendición y preguntas también son ilustrativos. Para compatibilidad, se acepta un `puntaje` individual únicamente cuando existe una sola respuesta abierta.

### Archivos, reportes y cierre de sesión

`POST /api/entregas` utiliza `multipart/form-data` con `curso`, `tarea`, `estudiante`, `revision`, `archivo` y el contexto opcional de unidad y sesión. La respuesta ofrece una URL de descarga si el archivo existe dentro del almacén administrado. `POST /api/respaldos/restaurar` también es multipart y recibe `revision` y `archivo`.

Para consultar reportes desde PowerShell:

```powershell
Invoke-RestMethod -Uri "$aulaUrl/api/reportes" -WebSession $aulaSesion
Invoke-WebRequest -Uri "$aulaUrl/api/reportes?formato=csv" `
    -WebSession $aulaSesion -OutFile "informe-academico.csv"
Invoke-WebRequest -Uri "$aulaUrl/api/reportes?formato=pdf" `
    -WebSession $aulaSesion -OutFile "informe-academico.pdf"
Invoke-RestMethod -Method Post -Uri "$aulaUrl/api/salir" -WebSession $aulaSesion
```

`GET /api/reportes` admite `formato=json|csv|pdf` y un código `curso` opcional. `GET /api/respaldos` devuelve el ZIP y está reservado al administrador.

### Errores y validaciones

| Código HTTP | Significado y respuesta esperada del cliente |
| --- | --- |
| `400` | Regla de negocio incumplida, nota fuera de rango o respaldo inválido. Revisar el mensaje `detail`. |
| `401` | Credenciales incorrectas, sesión ausente o caducada, o cuenta desactivada. Iniciar sesión de nuevo. |
| `403` | El rol, curso, identidad u origen de la solicitud no están permitidos. |
| `404` | Registro/contexto inexistente o archivo sin descarga disponible. |
| `409` | Otra operación guardó datos después de la lectura. Recargar el estado, revisar y reintentar. |
| `422` | Contrato de entrada inválido. La respuesta puede incluir `campos` con los detalles. |
| `503` | Error de acceso SQLite gestionado por la API. Comprobar disponibilidad del archivo y reintentar. |

La revisión optimista y los errores de dominio evitan confirmar operaciones incompletas. El cliente no debe tratar un error como un guardado exitoso.

## Diccionario de la base de datos

La base se crea automáticamente en `datos/aula.db`. SQLite pertenece a la biblioteca estándar de Python. Las conexiones del proyecto activan las claves foráneas.

`pk` es una clave interna numérica; los campos `codigo` representan identificadores del dominio. Los códigos locales de unidades y actividades se interpretan dentro de su contenedor. Las fechas se serializan en formato ISO. Los indicadores `activo` y `revisada` se reconstruyen como valores booleanos.

Los campos de credencial almacenan hashes, no contraseñas originales. `correcta` permanece en persistencia para corregir evaluaciones y no se devuelve en el estado público.

### Tabla `estado`

Versión del grafo y selección persistida. Contiene una única fila con id=1.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `id` | `INTEGER`, clave primaria |
| `revision` | `INTEGER`, no nulo |
| `curso_activo` | `TEXT` |
| `administrador` | `TEXT`, no nulo |
| `docente_defecto` | `TEXT`, no nulo |

### Tabla `usuarios`

Identidad, rol, credencial y datos específicos de cada usuario; activo conserva la desactivación sin borrar el registro.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `codigo` | `TEXT`, clave primaria |
| `rol` | `TEXT`, no nulo |
| `nombre` | `TEXT`, no nulo |
| `apellido` | `TEXT`, no nulo |
| `correo` | `TEXT`, no nulo |
| `credencial` | `TEXT`, no nulo |
| `especialidad` | `TEXT` |
| `grado` | `TEXT` |
| `seccion` | `TEXT` |
| `nivel` | `TEXT` |
| `activo` | `INTEGER`, no nulo, valor predeterminado `1` |

### Tabla `cursos`

Asignatura, grado y docente responsable.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `codigo` | `TEXT`, clave primaria |
| `nombre` | `TEXT`, no nulo |
| `grado` | `TEXT`, no nulo |
| `docente` | `TEXT`, referencia a `usuarios.codigo` |
| `activo` | `INTEGER`, no nulo, valor predeterminado `1` |

### Tabla `matriculas`

Relación muchos a muchos entre cursos y estudiantes. La combinación es única.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `curso` | `TEXT`, clave primaria compuesta, posición 1, referencia a `cursos.codigo` |
| `estudiante` | `TEXT`, clave primaria compuesta, posición 2, referencia a `usuarios.codigo` |

### Tabla `unidades`

Unidades pertenecientes a un curso, con código local y orden.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `curso` | `TEXT`, no nulo, referencia a `cursos.codigo` |
| `codigo` | `TEXT`, no nulo |
| `titulo` | `TEXT`, no nulo |
| `orden` | `INTEGER`, no nulo |

### Tabla `sesiones`

Clases pertenecientes a una unidad, con fecha y tema.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `unidad` | `INTEGER`, no nulo, referencia a `unidades.pk` |
| `codigo` | `TEXT`, no nulo |
| `fecha` | `TEXT`, no nulo |
| `tema` | `TEXT`, no nulo |

### Tabla `asistencias`

Estado de asistencia de un estudiante en una sesión.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `sesion` | `INTEGER`, no nulo, referencia a `sesiones.pk` |
| `codigo` | `TEXT`, no nulo |
| `fecha` | `TEXT`, no nulo |
| `estado` | `TEXT`, no nulo |
| `estudiante` | `TEXT`, no nulo, referencia a `usuarios.codigo` |

### Tabla `materiales`

Referencias a recursos educativos de una sesión.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `sesion` | `INTEGER`, no nulo, referencia a `sesiones.pk` |
| `codigo` | `TEXT`, no nulo |
| `titulo` | `TEXT`, no nulo |
| `formato` | `TEXT`, no nulo |
| `archivo` | `TEXT`, no nulo |

### Tabla `tareas`

Instrucciones y fecha límite de una actividad.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `sesion` | `INTEGER`, no nulo, referencia a `sesiones.pk` |
| `codigo` | `TEXT`, no nulo |
| `titulo` | `TEXT`, no nulo |
| `descripcion` | `TEXT`, no nulo |
| `fecha_limite` | `TEXT`, no nulo |

### Tabla `entregas`

Archivo, fecha, estado, calificación y observaciones de una entrega.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `tarea` | `INTEGER`, no nulo, referencia a `tareas.pk` |
| `codigo` | `TEXT`, no nulo |
| `estudiante` | `TEXT`, no nulo, referencia a `usuarios.codigo` |
| `archivo` | `TEXT`, no nulo |
| `fecha` | `TEXT` |
| `estado` | `TEXT`, no nulo |
| `nota` | `REAL`, no nulo |
| `observaciones` | `TEXT`, no nulo |

### Tabla `examenes`

Evaluaciones pertenecientes a una sesión, con título y duración orientativa.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `sesion` | `INTEGER`, no nulo, referencia a `sesiones.pk` |
| `codigo` | `TEXT`, no nulo |
| `titulo` | `TEXT`, no nulo |
| `duracion` | `INTEGER`, no nulo |

### Tabla `preguntas`

Tipo concreto, enunciado y puntos. correcta y opciones se serializan como JSON; criterio corresponde a la revisión abierta.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `examen` | `INTEGER`, no nulo, referencia a `examenes.pk` |
| `codigo` | `TEXT`, no nulo |
| `tipo` | `TEXT`, no nulo |
| `enunciado` | `TEXT`, no nulo |
| `puntaje` | `REAL`, no nulo |
| `correcta` | `TEXT` |
| `opciones` | `TEXT` |
| `criterio` | `TEXT` |

### Tabla `rendiciones`

Intentos por estudiante, con fechas, total y estado de revisión manual.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `examen` | `INTEGER`, no nulo, referencia a `examenes.pk` |
| `codigo` | `TEXT`, no nulo |
| `estudiante` | `TEXT`, no nulo, referencia a `usuarios.codigo` |
| `inicio` | `TEXT`, no nulo |
| `fin` | `TEXT` |
| `nota` | `REAL`, no nulo |
| `revisada` | `INTEGER`, no nulo |

### Tabla `respuestas`

Texto y puntaje de cada respuesta; enlaza una rendición y su pregunta.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `pk` | `INTEGER`, clave primaria |
| `rendicion` | `INTEGER`, no nulo, referencia a `rendiciones.pk` |
| `pregunta` | `INTEGER`, no nulo, referencia a `preguntas.pk` |
| `texto` | `TEXT`, no nulo |
| `puntaje` | `REAL`, no nulo |

### Tabla `sesiones_acceso`

Hash del token, código de usuario y vencimiento en segundos Unix. No tiene clave foránea al grafo para sobrevivir a su guardado completo.

| Columna | Tipo y restricciones principales |
| --- | --- |
| `token` | `TEXT`, clave primaria |
| `usuario` | `TEXT`, no nulo |
| `vence` | `REAL`, no nulo |

### Restricciones y migraciones

Los códigos de usuario y curso son claves primarias. Las matrículas son únicas por `(curso, estudiante)`. Las unidades son únicas por curso y código; las sesiones por unidad y código; las actividades por sesión y código; las entregas por tarea y código; las preguntas y rendiciones por examen y código.

La tabla `estado` exige `id=1`. El rol se limita a Administrador, Docente o Estudiante; las notas de entrega se restringen a 0–20. Algunas reglas adicionales, como los puntos de preguntas o la coincidencia de grado al matricular, se comprueban en contratos y servicios.

Las bases antiguas reciben la columna `activo` mediante una migración idempotente: primero se consultan las columnas con `PRAGMA table_info` y solo se añade si falta. No se reinicia la base para aplicar esta ampliación.

El guardado confirma el grafo completo en una transacción `BEGIN IMMEDIATE`, con revisión optimista. La tabla de sesiones de acceso se administra por separado. La restauración valida primero el respaldo, conserva una copia anterior y sustituye las tablas dentro de una transacción.

## Pruebas y verificación

Desde la raíz del proyecto:

```powershell
.\.venv\Scripts\python.exe -B -X utf8 -m unittest discover -s tests -v
npm.cmd --prefix frontend run build
```

| Archivo de pruebas | Cobertura principal |
| --- | --- |
| `test_sistema_academico.py` | Matrícula, colecciones, notas, pertenencia entre cursos y revisión. |
| `test_campos_formulario.py` | Conversión y validación de fechas, números, correo y selecciones de escritorio. |
| `test_persistencia.py` | Carga inicial, relaciones e identidad, credenciales, recuperación, reversión y revisión optimista. |
| `test_api_web.py` | Rutas de registro, actividades, archivos, calificaciones y conflictos. |
| `test_funciones_completas.py` | Autenticación, aislamiento por rol, edición, sesiones, evaluación personalizada, reportes y restauración. |

La última comprobación de esta entrega completó **33 pruebas** correctamente y compiló React. Las pruebas usan bases temporales separadas de `datos/aula.db`. También se revisaron en el navegador los tres roles, el editor, los selectores, la edición y los respaldos. La guía PDF y un informe de 400 matrículas se renderizaron para comprobar su presentación.

Cambiar solamente esta documentación no modifica el comportamiento de la aplicación. Al modificar código, vuelve a ejecutar las comprobaciones relacionadas con la función afectada.

## Mantenimiento y límites actuales

### Datos y archivos que deben conservarse

| Ruta | Uso |
| --- | --- |
| `datos/aula.db` | Base académica y sesiones de acceso. |
| `datos/entregas/` | Archivos subidos desde la web. |
| `datos/respaldos/` | Copias anteriores creadas automáticamente antes de restaurar. |
| `frontend/dist/` | Interfaz compilada; se regenera con Vite. |
| `.venv/` y `frontend/node_modules/` | Dependencias locales; se reinstalan desde los manifiestos. |

Git excluye la base, las entregas, respaldos, temporales y dependencias. Los datos ficticios se reproducen con el generador al abrir una base nueva. `.gitattributes` marca los PDF como binarios para conservar sus bytes al compartirlos con Git.

Para actualizar una instalación que no tenga cambios locales pendientes, detén el servidor, ejecuta `git pull`, reinstala los requisitos si cambiaron y vuelve a compilar React. Después inicia el proyecto con el Python de `.venv`.

### Material para la exposición

El archivo `output/pdf/Guia_POO_Sistema_Academico.pdf` contiene una guía de 11 páginas. Puede regenerarse desde la raíz con:

```powershell
.\.venv\Scripts\python.exe docs/generar_guia_pdf.py
```

El generador utiliza ReportLab. El Markdown técnico y esta documentación contienen más detalle que la guía resumida de exposición.

### Límites reales de esta entrega

- El servidor escucha en `127.0.0.1`: el arranque previsto es local.
- La duración de los exámenes no impone un temporizador ni supervisión de la evaluación.
- El modelo admite materiales didácticos, pero la web no incorpora un gestor completo para publicarlos y subir sus archivos.
- Los cursos nuevos incluyen una práctica inicial de POO; pueden añadirse evaluaciones propias desde la web.
- El método de cambio de contraseña existe en el modelo; la web no incluye recuperación de cuentas por correo ni una pantalla de cambio de contraseña.
- Tkinter conserva el acceso administrativo directo y una experiencia de demostración más reducida; los permisos de sesión y la gestión ampliada corresponden a la web.
- La persistencia guarda el grafo completo en cada operación. La revisión optimista controla conflictos, pero este diseño no está optimizado para grandes volúmenes o una institución con alta concurrencia.
- El resguardo implementa SHA-256 para comprobar integridad; no cifra el contenido del ZIP.
- Para publicar en Internet hay que configurar HTTPS, cookies seguras y el servidor de despliegue, además de sustituir o proteger los accesos ficticios.

Estos puntos delimitan el funcionamiento implementado; no son funciones que deban suponerse disponibles al exponer el proyecto.

## Inventario de importaciones y clases de Python

Las siguientes tablas se obtienen de los archivos de esta versión. Complementan las explicaciones de responsabilidades anteriores. Una importación estándar proporciona infraestructura; una importación relativa conecta módulos propios; una biblioteca externa ofrece funciones como HTTP o generación de PDF.

### `sistema_educativo.py`

**Importaciones:**

- `from gestion_academica.demo import main`
- `from gestion_academica.modelos.usuarios import Usuario, Docente, Estudiante, Administrador`
- `from gestion_academica.modelos.academico import Curso, UnidadTematica, SesionClase`
- `from gestion_academica.modelos.actividades import Asistencia, MaterialDidactico, Tarea, EntregaTarea`
- `from gestion_academica.modelos.preguntas import Pregunta, PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaAbierta, PreguntaOpcionMultiple`
- `from gestion_academica.modelos.evaluaciones import Examen, RespuestaEstudiante, RendicionExamen`
- `from gestion_academica.__main__ import main as iniciar`

### `gestion_academica/__init__.py`

Sin importaciones; define el paquete o su descripción.

### `gestion_academica/__main__.py`

**Importaciones:**

- `from argparse import ArgumentParser`
- `from importlib.util import find_spec`
- `from pathlib import Path`
- `import subprocess`
- `import sys`
- `from .demo import main as ejecutar`
- `from .interfaz.aplicacion import main as ejecutar`
- `from .web.servidor import iniciar`

**Funciones del módulo:** `main`.

### `gestion_academica/demo.py`

**Importaciones:**

- `from __future__ import annotations`
- `from datetime import date, timedelta`
- `from .modelos.academico import Curso`
- `from .modelos.preguntas import PreguntaAbierta, PreguntaOpcionMultiple, PreguntaRespuestaCorta, PreguntaVerdaderoFalso`
- `from .modelos.usuarios import Administrador, Docente, Estudiante, Usuario`

**Funciones del módulo:** `main`.

### `gestion_academica/interfaz/__init__.py`

Sin importaciones; define el paquete o su descripción.

### `gestion_academica/interfaz/aplicacion.py`

**Importaciones:**

- `from __future__ import annotations`
- `from datetime import date`
- `import tkinter as tk`
- `from tkinter import ttk, messagebox`
- `import sqlite3`
- `from ..servicios.sistema_academico import SistemaAcademico`
- `from .componentes import CampoFormulario, Formulario`
- `from .tema import TemaVisual`
- `from .vistas import VistaEvaluaciones, VistaTareas`
- `from .directorios import VistaInicio, VistaCursos, VistaDocentes, VistaDirectorioEstudiantes`

**Clases:**

- `Aplicacion` hereda de `tk.Tk`. Métodos y propiedades: `__init__`, `_estructura`, `_cambiar_curso`, `activar_curso`, `actualizar`, `mostrar`, `nuevo_curso`.

**Funciones del módulo:** `main`.

### `gestion_academica/interfaz/componentes.py`

**Importaciones:**

- `from __future__ import annotations`
- `from dataclasses import dataclass`
- `from datetime import date`
- `import math`
- `import tkinter as tk`
- `from tkinter import ttk`
- `from .tema import TemaVisual as T`

**Clases:**

- `PanelDesplazable` hereda de `ttk.Frame`. Métodos y propiedades: `__init__`, `_ajustar_region`, `_ajustar_ancho`, `_rueda`, `mostrar_control`, `enlazar_rueda`.
- `TarjetaResumen` hereda de `tk.Frame`. Métodos y propiedades: `__init__`.
- `TablaDatos` hereda de `ttk.Frame`. Métodos y propiedades: `__init__`, `seleccionado`.
- `CampoFormulario`. Métodos y propiedades: `validar`.
- `Formulario` hereda de `tk.Toplevel`. Métodos y propiedades: `__init__`, `confirmar`, `cancelar`.

### `gestion_academica/interfaz/directorios.py`

**Importaciones:**

- `from datetime import date`
- `import tkinter as tk`
- `from tkinter import ttk, messagebox`
- `from .componentes import CampoFormulario as Campo, TablaDatos, TarjetaResumen`
- `from .tema import TemaVisual as T`
- `from .vistas import VistaAcademica, VistaEstudiantes`

**Clases:**

- `AvatarIniciales` hereda de `tk.Canvas`. Métodos y propiedades: `__init__`.
- `VistaInicio` hereda de `VistaAcademica`. Métodos y propiedades: `__init__`, `abrir_curso`, `abrir_cursos`.
- `TarjetaCurso` hereda de `ttk.Frame`. Métodos y propiedades: `__init__`.
- `VistaCursos` hereda de `VistaAcademica`. Métodos y propiedades: `__init__`, `renderizar`, `abrir`, `nuevo_curso`.
- `VistaDocentes` hereda de `VistaAcademica`. Métodos y propiedades: `__init__`, `renderizar`, `ver_cursos`, `registrar_docente`.
- `VistaDirectorioEstudiantes` hereda de `VistaEstudiantes`. Métodos y propiedades: `_construir`, `renderizar`, `registrar_asistencia`, `ver_ficha`.
- `FichaEstudiante` hereda de `tk.Toplevel`. Métodos y propiedades: `__init__`.

### `gestion_academica/interfaz/tema.py`

**Importaciones:**

- `from tkinter import ttk`
- `from tkinter.font import families, nametofont`

**Clases:**

- `TemaVisual`. Métodos y propiedades: `__init__`.

### `gestion_academica/interfaz/vistas.py`

**Importaciones:**

- `from datetime import date, timedelta`
- `from pathlib import Path`
- `import tkinter as tk`
- `from tkinter import filedialog, messagebox, ttk`
- `from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaOpcionMultiple`
- `from .componentes import CampoFormulario as Campo`
- `from .componentes import Formulario, PanelDesplazable, TablaDatos`

**Clases:**

- `VistaAcademica` hereda de `ttk.Frame`. Métodos y propiedades: `__init__`, `sesion`, `formulario`, `seleccionar`, `campo_estudiante`, `codigo_estudiante`, `finalizar`.
- `VistaEstudiantes` hereda de `VistaAcademica`. Métodos y propiedades: `__init__`, `_construir`, `matricular`, `registrar_asistencia`.
- `VistaTareas` hereda de `VistaAcademica`. Métodos y propiedades: `__init__`, `nueva_tarea`, `entregar`, `calificar_entrega`.
- `VistaEvaluaciones` hereda de `VistaAcademica`. Métodos y propiedades: `__init__`, `responder_examen`, `revisar_examen`.

### `gestion_academica/modelos/__init__.py`

Sin importaciones; define el paquete o su descripción.

### `gestion_academica/modelos/academico.py`

**Importaciones:**

- `from __future__ import annotations`
- `from datetime import date`
- `from typing import TYPE_CHECKING`
- `from .actividades import Asistencia, MaterialDidactico, Tarea`
- `from .evaluaciones import Examen`
- `from .usuarios import Docente, Estudiante`

**Clases:**

- `Curso`. Métodos y propiedades: `__init__`, `activo`, `establecer_activo`, `actualizar`, `agregar_unidad`, `_set_docente`, `_agregar_estudiante`, `id_curso`, `nombre`, `grado`, `docente`, `estudiantes`, `unidades`.
- `UnidadTematica`. Métodos y propiedades: `__init__`, `agregar_sesion`, `id_unidad`, `titulo`, `orden`, `sesiones`.
- `SesionClase`. Métodos y propiedades: `__init__`, `_agregar_asistencia`, `_agregar_material`, `_agregar_tarea`, `_agregar_examen`, `id_sesion`, `fecha`, `tema`, `asistencias`, `materiales`, `tareas`, `examenes`.

### `gestion_academica/modelos/actividades.py`

**Importaciones:**

- `from __future__ import annotations`
- `from datetime import date`
- `from pathlib import Path`
- `from typing import TYPE_CHECKING`
- `from .usuarios import Estudiante`

**Clases:**

- `Asistencia`. Métodos y propiedades: `__init__`, `id_asistencia`, `fecha`, `estado`, `estudiante`.
- `MaterialDidactico`. Métodos y propiedades: `__init__`, `descargar`, `id_material`, `titulo`, `tipo_formato`, `url_archivo`.
- `Tarea`. Métodos y propiedades: `__init__`, `_registrar_entrega`, `id_tarea`, `titulo`, `descripcion`, `fecha_limite`, `entregas`.
- `EntregaTarea`. Métodos y propiedades: `__init__`, `enviar`, `calificar`, `id_entrega`, `archivo_enviado`, `fecha_entrega`, `estado_entrega`, `nota`, `observaciones`, `estudiante`.

### `gestion_academica/modelos/credencial.py`

**Importaciones:**

- `import hashlib`
- `import hmac`
- `import secrets`

**Clases:**

- `Credencial`. Métodos y propiedades: `__init__`, `desde_hash`, `hash`, `verificar`.

### `gestion_academica/modelos/evaluaciones.py`

**Importaciones:**

- `from __future__ import annotations`
- `from datetime import datetime`
- `from typing import TYPE_CHECKING`
- `from .preguntas import Pregunta`
- `from .usuarios import Estudiante`

**Clases:**

- `Examen`. Métodos y propiedades: `__init__`, `agregar_pregunta`, `_registrar_rendicion`, `id_examen`, `titulo`, `duracion_minutos`, `preguntas`, `rendiciones`.
- `RespuestaEstudiante`. Métodos y propiedades: `__init__`, `_set_puntaje`, `pregunta`, `respuesta_texto`, `puntaje_obtenido`.
- `RendicionExamen`. Métodos y propiedades: `__init__`, `responder`, `calificar_automatico`, `calificar_manual`, `calcular_nota_final`, `id_rendicion`, `fecha_inicio`, `fecha_fin`, `nota_final`, `estudiante`, `respuestas`.

### `gestion_academica/modelos/preguntas.py`

**Importaciones:**

- `from __future__ import annotations`
- `from abc import ABC, abstractmethod`

**Clases:**

- `Pregunta` hereda de `ABC`. Métodos y propiedades: `__init__`, `evaluar`, `requiere_revision_manual`, `id_pregunta`, `enunciado`, `puntaje`.
- `PreguntaVerdaderoFalso` hereda de `Pregunta`. Métodos y propiedades: `__init__`, `evaluar`.
- `PreguntaRespuestaCorta` hereda de `Pregunta`. Métodos y propiedades: `__init__`, `evaluar`.
- `PreguntaAbierta` hereda de `Pregunta`. Métodos y propiedades: `__init__`, `evaluar`, `requiere_revision_manual`, `criterio_evaluacion`.
- `PreguntaOpcionMultiple` hereda de `Pregunta`. Métodos y propiedades: `__init__`, `evaluar`, `opciones`.

### `gestion_academica/modelos/usuarios.py`

**Importaciones:**

- `from __future__ import annotations`
- `from abc import ABC`
- `from datetime import date`
- `from typing import TYPE_CHECKING`
- `from .actividades import Asistencia, EntregaTarea, MaterialDidactico, Tarea`
- `from .evaluaciones import Examen, RendicionExamen`
- `from .credencial import Credencial`
- `from .academico import Curso, SesionClase`

**Clases:**

- `Usuario` hereda de `ABC`. Métodos y propiedades: `__init__`, `activo`, `establecer_activo`, `actualizar`, `autenticar`, `cambiar_contrasenia`, `credencial_hash`, `codigo_institucional`, `nombre`, `apellido`, `correo`, `__str__`.
- `Docente` hereda de `Usuario`. Métodos y propiedades: `__init__`, `publicar_material`, `crear_tarea`, `crear_examen`, `registrar_asistencia`, `_asociar_curso`, `especialidad`, `cursos`.
- `Estudiante` hereda de `Usuario`. Métodos y propiedades: `__init__`, `ver_cursos`, `entregar_tarea`, `rendir_examen`, `_asociar_curso`, `grado`, `seccion`.
- `Administrador` hereda de `Usuario`. Métodos y propiedades: `__init__`, `gestionar_usuarios`, `asignar_docente`, `matricular_estudiante`, `nivel_acceso`.

### `gestion_academica/persistencia/__init__.py`

Sin importaciones; define el paquete o su descripción.

### `gestion_academica/persistencia/conexion.py`

**Importaciones:**

- `from pathlib import Path`
- `import sqlite3`
- `from contextlib import contextmanager`

**Clases:**

- `BaseDatos`. Métodos y propiedades: `__init__`, `conectar`.

### `gestion_academica/persistencia/repositorios.py`

**Importaciones:**

- `from datetime import date, datetime`
- `import json`
- `import sqlite3`
- `from .conexion import BaseDatos`
- `from ..modelos.academico import Curso, UnidadTematica, SesionClase`
- `from ..modelos.actividades import Asistencia, MaterialDidactico, Tarea, EntregaTarea`
- `from ..modelos.credencial import Credencial`
- `from ..modelos.evaluaciones import Examen, RendicionExamen, RespuestaEstudiante`
- `from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaOpcionMultiple, PreguntaAbierta`
- `from ..modelos.usuarios import Administrador, Docente, Estudiante`
- `from ..servicios.sistema_academico import SistemaAcademico`

**Clases:**

- `RepositorioUsuarios`. Métodos y propiedades: `guardar`, `cargar`.
- `RepositorioAcademico`. Métodos y propiedades: `guardar`, `cargar`.
- `RepositorioActividades`. Métodos y propiedades: `guardar`, `cargar`.
- `RepositorioEvaluaciones`. Métodos y propiedades: `guardar`, `cargar`.
- `ConflictoRevision` hereda de `ValueError`. Métodos y propiedades: .
- `RepositorioSistema`. Métodos y propiedades: `__init__`, `guardar`, `cargar`.

### `gestion_academica/servicios/__init__.py`

Sin importaciones; define el paquete o su descripción.

### `gestion_academica/servicios/datos_ejemplo.py`

**Importaciones:**

- `from datetime import date, timedelta`
- `from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaOpcionMultiple, PreguntaAbierta`
- `from ..modelos.usuarios import Administrador, Docente, Estudiante`
- `from .sistema_academico import SistemaAcademico`

**Clases:**

- `GeneradorDatosEjemplo`. Métodos y propiedades: `crear`.

### `gestion_academica/servicios/evaluaciones.py`

**Importaciones:**

- `from math import isfinite`
- `from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaOpcionMultiple, PreguntaAbierta`

**Clases:**

- `FabricaPreguntas`. Métodos y propiedades: `crear`.

### `gestion_academica/servicios/reportes.py`

**Importaciones:**

- `import csv`
- `from io import BytesIO, StringIO`
- `from xml.sax.saxutils import escape`
- `from reportlab.lib import colors`
- `from reportlab.lib.pagesizes import A4, landscape`
- `from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle`
- `from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle`

**Clases:**

- `ReporteAcademico`. Métodos y propiedades: `filas`.
- `ExportadorCSV`. Métodos y propiedades: `exportar`.
- `ExportadorPDF`. Métodos y propiedades: `exportar`.

### `gestion_academica/servicios/respaldos.py`

**Importaciones:**

- `from datetime import datetime`
- `from hashlib import sha256`
- `from io import BytesIO`
- `import json`
- `from pathlib import Path, PurePosixPath`
- `import shutil`
- `import sqlite3`
- `from contextlib import contextmanager`
- `from tempfile import TemporaryDirectory`
- `from uuid import uuid4`
- `from zipfile import ZipFile, BadZipFile, ZIP_DEFLATED`
- `from ..persistencia.repositorios import RepositorioSistema`
- `from ..persistencia.repositorios import ConflictoRevision`

**Clases:**

- `GestorRespaldos`. Métodos y propiedades: `__init__`, `crear`, `restaurar`.

**Funciones del módulo:** `conexion`.

### `gestion_academica/servicios/seguridad.py`

**Importaciones:**

- `import hashlib`
- `import secrets`
- `import time`
- `from ..modelos.usuarios import Administrador, Docente, Estudiante`
- `from ..persistencia.conexion import BaseDatos`

**Clases:**

- `ErrorAcceso` hereda de `Exception`. Métodos y propiedades: `__init__`.
- `ServicioAutenticacion`. Métodos y propiedades: `__init__`, `huella`, `iniciar`, `identificar`, `cerrar`.
- `PoliticaAcceso`. Métodos y propiedades: `cursos`, `autorizar`.

### `gestion_academica/servicios/sistema_academico.py`

**Importaciones:**

- `from __future__ import annotations`
- `from datetime import date, timedelta`
- `from .transacciones import operacion_persistente`
- `from ..modelos.academico import Curso, SesionClase`
- `from ..modelos.actividades import Asistencia, EntregaTarea, Tarea`
- `from ..modelos.evaluaciones import RendicionExamen`
- `from ..modelos.preguntas import PreguntaAbierta, PreguntaRespuestaCorta, PreguntaVerdaderoFalso`
- `from ..modelos.usuarios import Administrador, Docente, Estudiante, Usuario`
- `from ..persistencia.repositorios import RepositorioSistema`
- `from .datos_ejemplo import GeneradorDatosEjemplo`
- `from .evaluaciones import FabricaPreguntas`

**Clases:**

- `SistemaAcademico`. Métodos y propiedades: `__init__`, `abrir_persistente`, `persistente`, `docentes`, `estudiantes`, `sesiones`, `registrar_docente`, `matricular_existente`, `con_datos_ejemplo`, `usuarios`, `cursos`, `curso`, `sesion`, `unidad`, `examen`, `seleccionar_curso`, `crear_curso`, `matricular_estudiante`, `buscar_estudiante`, `registrar_asistencia`, `crear_tarea`, `entregar_tarea`, `calificar_entrega`, `responder_examen`, `revisar_respuesta_abierta`, `esta_revisada`, `actualizar_usuario`, `activar_registro`, `actualizar_curso`, `crear_unidad`, `crear_sesion`, `crear_examen_personalizado`, `revisar_abiertas`.

### `gestion_academica/servicios/transacciones.py`

**Importaciones:**

- `from copy import deepcopy`
- `from functools import wraps`

**Clases:**

- `EstadoObjetos`. Métodos y propiedades: `__init__`, `restaurar`.

**Funciones del módulo:** `operacion_persistente`.

### `gestion_academica/web/__init__.py`

Sin importaciones; define el paquete o su descripción.

### `gestion_academica/web/api.py`

**Importaciones:**

- `from pathlib import Path`
- `from threading import RLock`
- `from urllib.parse import urlsplit`
- `import sqlite3`
- `from contextvars import ContextVar`
- `from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request`
- `from fastapi.exceptions import RequestValidationError`
- `from fastapi.responses import FileResponse, JSONResponse, Response`
- `from fastapi.staticfiles import StaticFiles`
- `from ..persistencia.conexion import BaseDatos`
- `from ..persistencia.repositorios import ConflictoRevision`
- `from ..servicios.sistema_academico import SistemaAcademico`
- `from .archivos import AlmacenArchivos`
- `from .presentacion import PresentacionAcademica`
- `from ..servicios.seguridad import ServicioAutenticacion, PoliticaAcceso, ErrorAcceso`
- `from .esquemas import DocenteNuevo, EstudianteNuevo, CursoNuevo, MatriculaNueva, AsistenciaNueva, TareaNueva, Calificacion, RespuestasNuevas, RevisionNueva, Acceso, UsuarioEditado, CursoEditado, Activacion, UnidadNueva, SesionNueva, ExamenNuevo`
- `from ..servicios.reportes import ReporteAcademico, ExportadorCSV, ExportadorPDF`
- `from ..servicios.respaldos import GestorRespaldos`
- `from ..modelos.usuarios import Estudiante`

**Clases:**

- `ApiAcademica`. Métodos y propiedades: `__init__`, `usuario`, `contexto`, `buscar`, `estado`, `ejecutar`.

**Funciones del módulo:** `crear_app`.

### `gestion_academica/web/archivos.py`

**Importaciones:**

- `from pathlib import Path`
- `import re`
- `from uuid import uuid4`

**Clases:**

- `AlmacenArchivos`. Métodos y propiedades: `__init__`, `guardar`, `disponible`, `nombre_original`, `eliminar`.

### `gestion_academica/web/esquemas.py`

**Importaciones:**

- `from datetime import date`
- `from typing import Annotated, Literal`
- `from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, field_validator`

**Clases:**

- `Operacion` hereda de `BaseModel`. Métodos y propiedades: .
- `Persona` hereda de `Operacion`. Métodos y propiedades: `correo_valido`.
- `DocenteNuevo` hereda de `Persona`. Métodos y propiedades: .
- `EstudianteNuevo` hereda de `Persona`. Métodos y propiedades: .
- `CursoNuevo` hereda de `Operacion`. Métodos y propiedades: .
- `MatriculaNueva` hereda de `Operacion`. Métodos y propiedades: .
- `AsistenciaNueva` hereda de `MatriculaNueva`. Métodos y propiedades: .
- `TareaNueva` hereda de `Operacion`. Métodos y propiedades: .
- `Calificacion` hereda de `Operacion`. Métodos y propiedades: .
- `RespuestasNuevas` hereda de `MatriculaNueva`. Métodos y propiedades: .
- `RevisionNueva` hereda de `Operacion`. Métodos y propiedades: .
- `Acceso` hereda de `BaseModel`. Métodos y propiedades: .
- `UsuarioEditado` hereda de `Operacion`. Métodos y propiedades: .
- `CursoEditado` hereda de `Operacion`. Métodos y propiedades: .
- `Activacion` hereda de `Operacion`. Métodos y propiedades: .
- `UnidadNueva` hereda de `Operacion`. Métodos y propiedades: .
- `SesionNueva` hereda de `Operacion`. Métodos y propiedades: .
- `PreguntaNueva` hereda de `BaseModel`. Métodos y propiedades: .
- `ExamenNuevo` hereda de `Operacion`. Métodos y propiedades: .

### `gestion_academica/web/presentacion.py`

**Importaciones:**

- `from urllib.parse import urlencode`
- `from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaOpcionMultiple`
- `from ..modelos.usuarios import Administrador, Docente, Estudiante`
- `from ..servicios.seguridad import PoliticaAcceso`

**Clases:**

- `PresentacionAcademica`. Métodos y propiedades: `__init__`, `estudiante`, `docente`, `pregunta`, `examen`, `tarea`, `contenido_sesion`, `estado`.

### `gestion_academica/web/servidor.py`

**Importaciones:**

- `from pathlib import Path`
- `import socket`
- `from threading import Timer`
- `import webbrowser`
- `import uvicorn`
- `from .api import crear_app`

**Funciones del módulo:** `iniciar`.

### `docs/generar_guia_pdf.py`

**Importaciones:**

- `from pathlib import Path`
- `from xml.sax.saxutils import escape`
- `from reportlab.lib import colors`
- `from reportlab.lib.pagesizes import A4`
- `from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet`
- `from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak`

**Funciones del módulo:** `texto`, `tabla`, `generar`.

### `tests/test_api_web.py`

**Importaciones:**

- `from pathlib import Path`
- `from shutil import copyfile`
- `from tempfile import TemporaryDirectory`
- `import unittest`
- `from unittest.mock import patch`
- `from fastapi.testclient import TestClient`
- `from gestion_academica.persistencia.repositorios import RepositorioSistema, ConflictoRevision`
- `from gestion_academica.servicios.sistema_academico import SistemaAcademico`
- `from gestion_academica.web.api import crear_app`

**Clases:**

- `ApiWebTests` hereda de `unittest.TestCase`. Métodos y propiedades: `setUpClass`, `tearDownClass`, `setUp`, `estado`, `enviar`, `test_presentacion_publica_y_frontend`, `test_registro_docente_curso_estudiante_y_matricula`, `test_asistencia_y_tarea_validaciones`, `test_archivo_subida_descarga_y_calificacion`, `test_conflicto_de_revision_y_limpieza_archivo`, `test_responder_y_revisar_examen`, `test_origen_externo_y_archivo_de_ejemplo`, `test_conflicto_durante_guardado_devuelve_409`.

### `tests/test_campos_formulario.py`

**Importaciones:**

- `import unittest`
- `from gestion_academica.interfaz.componentes import CampoFormulario`

**Clases:**

- `CampoFormularioTests` hereda de `unittest.TestCase`. Métodos y propiedades: `test_numero_rechaza_texto_no_finitos_y_fuera_de_rango`, `test_fecha_valida_y_fecha_imposible`, `test_seleccion_obligatoria_y_opciones`, `test_correo_y_observaciones_opcionales`.

### `tests/test_funciones_completas.py`

**Importaciones:**

- `from io import BytesIO`
- `import json`
- `from zipfile import ZipFile, ZIP_DEFLATED`
- `import unittest`
- `import test_api_web as apoyo`
- `from gestion_academica.servicios.sistema_academico import SistemaAcademico`

**Clases:**

- `FuncionesCompletasTests` hereda de `unittest.TestCase`. Métodos y propiedades: `entrar`, `test_autenticacion_cookie_y_revocacion`, `test_docente_limitado_a_sus_cursos`, `test_estudiante_ve_solo_su_historial_y_no_califica`, `test_edicion_reasignacion_y_desactivacion_conservan_historial`, `test_varias_sesiones_examenes_y_revision_de_todas_las_abiertas`, `test_reportes_csv_y_pdf`, `test_respaldo_restauracion_y_revocacion_de_sesiones`, `test_respaldo_invalido_no_modifica_base`.

### `tests/test_persistencia.py`

**Importaciones:**

- `from contextlib import closing`
- `from datetime import date`
- `from pathlib import Path`
- `from shutil import copyfile`
- `from tempfile import TemporaryDirectory`
- `import sqlite3`
- `import unittest`
- `from unittest.mock import patch`
- `from gestion_academica.servicios.sistema_academico import SistemaAcademico`

**Clases:**

- `PersistenciaTests` hereda de `unittest.TestCase`. Métodos y propiedades: `setUpClass`, `tearDownClass`, `setUp`, `recargar`, `test_carga_inicial_unica_y_distribucion`, `test_identidad_relaciones_y_credenciales`, `test_guardar_matricula_asistencia_y_curso_docente`, `test_recupera_actividad_entrega_y_revision`, `test_fallo_de_guardado_restaura_objetos_y_base`, `test_otra_ventana_no_sobrescribe_cambios`, `test_restriccion_matricula_y_seleccion_al_reabrir`.

### `tests/test_sistema_academico.py`

**Importaciones:**

- `import unittest`
- `from datetime import date`
- `from gestion_academica.servicios.sistema_academico import SistemaAcademico`

**Clases:**

- `SistemaAcademicoTests` hereda de `unittest.TestCase`. Métodos y propiedades: `setUp`, `test_datos_iniciales_y_copias_de_colecciones`, `test_matricula_asistencia_y_rechazo_de_duplicados`, `test_entrega_y_calificacion_fuera_de_rango`, `test_operaciones_entre_cursos_se_rechazan`, `test_respuestas_invalidas_conservan_las_rendiciones`, `test_revision_y_notas_se_conservan_al_cambiar_de_curso`.
