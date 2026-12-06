# Sistema de gestión académica

Aplicación web de gestión académica con React, una API FastAPI en Python y SQLite. Los modelos, servicios y repositorios implementan la lógica mediante programación orientada a objetos (POO). La interfaz incluye estudiantes, docentes, cursos, asistencia, tareas y evaluaciones.

## Funcionalidades

- **Usuarios y matrícula.** El administrador registra usuarios, asigna docentes a cursos y matricula estudiantes.
- **Organización de los cursos.** Cada curso se divide en unidades temáticas, que a su vez contienen sesiones de clase.
- **Actividades por sesión.** El docente registra asistencia, publica referencias a materiales didácticos y crea tareas y exámenes.
- **Entregas y calificaciones.** El sistema compara la fecha de entrega con la fecha límite para marcar entregas tardías. Las tareas se califican de 0 a 20 y pueden incluir observaciones.
- **Evaluación de exámenes.** Las preguntas de verdadero o falso, opción múltiple y respuesta corta se califican automáticamente. Las preguntas abiertas se califican de forma manual. La nota del examen es la suma de los puntajes obtenidos.

## Preparación inicial en Windows

Necesitas Python 3.10 o posterior y Node.js 20.19 o posterior compatible con Vite 7. La versión verificada utiliza Python 3.14 y Node.js 24.22.

Desde PowerShell, en la raíz del proyecto, prepara las dependencias y compila React.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
npm.cmd --prefix frontend ci
npm.cmd --prefix frontend run build
```

## Ejecutar la aplicación web

```powershell
python sistema_educativo.py
```

El comando utiliza `.venv` si las dependencias están instaladas allí, inicia Python y abre el navegador en [Aula local](http://127.0.0.1:8000). React y la API se sirven desde el mismo proceso. Para cerrar el servidor, pulsa Ctrl+C en su terminal.

También puedes utilizar los siguientes comandos.

```powershell
python -m gestion_academica
python sistema_educativo.py --sin-navegador
python sistema_educativo.py --puerto 8001
```

La navegación incluye Inicio, Cursos, Estudiantes, Docentes, Tareas y Evaluaciones. Los formularios crean registros reales mediante la API y muestran confirmación o errores. Las fichas permiten matricular estudiantes existentes en otros cursos de su grado.

El curso activo se elige en Tareas y Evaluaciones o al abrir una tarjeta de curso. Cada solicitud de escritura indica explícitamente el curso para evitar mezclar operaciones entre pestañas.

### Desarrollo de la interfaz

Para trabajar con recarga automática, inicia la API en una terminal y Vite en otra.

```powershell
python sistema_educativo.py --sin-navegador
npm.cmd --prefix frontend run dev
```

Vite muestra la dirección de desarrollo y reenvía `/api` al servidor Python del puerto 8000. Después de cambiar el frontend, ejecuta `npm.cmd --prefix frontend run build` para actualizar la versión servida por Python.

### Interfaz de escritorio

La interfaz Tkinter está disponible con este comando.

```powershell
python sistema_educativo.py --escritorio
```

## Base de datos y ejemplos

La primera apertura crea automáticamente `datos/aula.db` con SQLite, incluido en Python. La carga inicial tarda unos segundos porque genera credenciales individuales. Las siguientes aperturas recuperan los datos existentes.

| Datos ficticios iniciales | Cantidad |
| --- | --- |
| Estudiantes de tercero | 100 |
| Docentes y cursos | 10 docentes y 10 cursos |
| Matrículas | 400, con cuatro cursos por estudiante y 40 estudiantes por curso |
| Secciones | A, B, C, D y E, con 20 estudiantes cada una |
| Unidades y sesiones | Una unidad y dos sesiones por curso |
| Tareas y exámenes | Dos tareas y una práctica de cuatro preguntas por curso |

Los cursos son Matemática, Comunicación, Inglés, Biología, Física, Química, Historia, Geografía, Arte y Tecnología. Incluyen asistencias, materiales de referencia, entregas y resultados ficticios para explorar la aplicación. Los correos utilizan `example.com`.

Los cambios se guardan al completar cada operación y se conservan al cerrar. La carga inicial se realiza una vez. Las matrículas duplicadas se rechazan. Si otra ventana guarda una versión posterior, la aplicación pide volver a abrir antes de guardar para evitar sobrescribirla.

La base se localiza desde la carpeta del proyecto, independientemente del directorio de la terminal. El archivo `.db` y sus auxiliares están excluidos de Git. Para trasladar datos y archivos juntos utiliza la sección **Respaldos** de la web.

La web requiere iniciar sesión. Las contraseñas se guardan mediante PBKDF2 con una sal individual. La interfaz Tkinter conserva el acceso directo de administración local.

| Rol de demostración | Código | Contraseña |
| --- | --- | --- |
| Administrador | `ADM001` | `AulaDemo2026` |
| Docente | `DOC001` a `DOC010` | `AulaDemo2026` |
| Estudiante | `EST001` a `EST100` | `AulaDemo2026` |

Estos accesos pertenecen a los datos ficticios iniciales. Los usuarios creados posteriormente utilizan la contraseña indicada al registrarlos.

La web permite adjuntar archivos de hasta 25 MB y los guarda en `datos/entregas/`. Las entregas subidas desde el navegador se pueden descargar. Las referencias a materiales y archivos incluidos en los ejemplos son ficticias y aparecen como referencias de archivo.

## Demostración en consola

Para ejecutar el ejemplo original en la terminal, agrega `--demo` a cualquiera de los dos comandos.

```bash
python sistema_educativo.py --demo
python -m gestion_academica --demo
```

Esta es la salida esperada.

```text
Entrega: CALIFICADA | nota 18
Nota final del examen: 18 / 20
Ana Flores (EST01) cursa Matemática con Luis Huamán (DOC01)
```

## Estructura del proyecto

La [guía de arquitectura y POO](docs/ARQUITECTURA_POO.md) explica cada carpeta, las importaciones, las clases, sus relaciones, los casos de uso y los criterios para ampliar el sistema. Incluye diagramas y un ejemplo del servicio sin interfaz gráfica.

```text
ProyectoPOO/
├── .gitignore
├── README.md
├── sistema_educativo.py
├── requirements.txt
├── frontend/
│   ├── package.json
│   ├── package-lock.json
│   ├── index.html
│   ├── vite.config.js
│   └── src/
│       ├── advanced.jsx
│       ├── App.jsx
│       ├── screens.jsx
│       ├── components.jsx
│       ├── formularios.jsx
│       ├── api.js
│       ├── main.jsx
│       └── styles.css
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
    ├── interfaz/
    │   ├── __init__.py
    │   ├── aplicacion.py
    │   ├── tema.py
    │   ├── componentes.py
    │   ├── vistas.py
    │   └── directorios.py
    └── modelos/
        ├── __init__.py
        ├── usuarios.py
        ├── credencial.py
        ├── academico.py
        ├── actividades.py
        ├── preguntas.py
        └── evaluaciones.py
```

| Archivo | Responsabilidad |
| --- | --- |
| `sistema_educativo.py` | Inicia la aplicación y permite seguir importando las clases desde el módulo original. |
| `gestion_academica/__main__.py` | Selecciona web, escritorio o consola y localiza el entorno virtual. |
| `frontend/src/` | Componentes React, formularios y comunicación HTTP. |
| `gestion_academica/web/` | API, validación de solicitudes, presentación pública, archivos y arranque del servidor. |
| `gestion_academica/interfaz/aplicacion.py` | Compone la ventana y coordina la navegación entre las seis pantallas. |
| `gestion_academica/interfaz/tema.py` | Centraliza la paleta, los estilos y la selección de tipografía. |
| `gestion_academica/interfaz/componentes.py` | Define tarjetas, tablas, panel desplazable y formularios reutilizables. |
| `gestion_academica/interfaz/vistas.py` | Define la base de las vistas y las operaciones académicas de estudiantes, tareas y evaluaciones. |
| `gestion_academica/interfaz/directorios.py` | Define el inicio global, tarjetas de cursos, directorios y ficha del estudiante. |
| `gestion_academica/persistencia/` | Conexión SQLite y repositorios que guardan y reconstruyen las entidades. |
| `gestion_academica/servicios/datos_ejemplo.py` | Genera el escenario inicial con usuarios ficticios y actividades. |
| `gestion_academica/servicios/transacciones.py` | Restaura el estado en memoria cuando una operación persistente falla. |
| `gestion_academica/servicios/sistema_academico.py` | Define `SistemaAcademico`, que coordina los casos de uso y el estado académico de la aplicación. |
| `gestion_academica/demo.py` | Contiene la función `main()` con el recorrido de ejemplo. |
| `gestion_academica/modelos/usuarios.py` | Define `Usuario`, `Administrador`, `Docente` y `Estudiante`. |
| `gestion_academica/modelos/academico.py` | Define `Curso`, `UnidadTematica` y `SesionClase`. |
| `gestion_academica/modelos/actividades.py` | Define `Asistencia`, `MaterialDidactico`, `Tarea` y `EntregaTarea`. |
| `gestion_academica/modelos/preguntas.py` | Define la clase base `Pregunta` y sus cuatro tipos. |
| `gestion_academica/modelos/evaluaciones.py` | Define `Examen`, `RendicionExamen` y `RespuestaEstudiante`. |

Para utilizar las clases en otro archivo, impórtalas desde su módulo correspondiente.

```python
from gestion_academica.modelos.academico import Curso
from gestion_academica.modelos.usuarios import Administrador, Estudiante
```

## Diseño orientado a objetos

| Concepto | Aplicación en el código |
| --- | --- |
| Abstracción y herencia | `Usuario` es la clase base común de los tres roles. `Pregunta` es abstracta y exige implementar `evaluar()` en sus subclases concretas. |
| Encapsulamiento | Las clases exponen propiedades de lectura con `@property` y devuelven copias de sus listas para proteger las colecciones internas. |
| Composición | Un `Curso` crea sus objetos `UnidadTematica`, y cada unidad crea sus objetos `SesionClase`. |
| Polimorfismo | `RendicionExamen` llama a `evaluar()` para que cada tipo de pregunta de corrección automática aplique su propia regla. |
| Colaboración y responsabilidades | React presenta los datos, `ApiAcademica` conecta HTTP con `SistemaAcademico` y las entidades administran su estado académico. Tkinter utiliza el mismo servicio. |

## Pruebas

```bash
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Las pruebas cubren las reglas del servicio, validaciones de campos, carga inicial, relaciones entre objetos, credenciales, recuperación desde SQLite, rechazo de duplicados, reversión de errores y conflictos entre ventanas. Las pruebas de API incluyen registros, matrículas, asistencia, subida y descarga de archivos, calificaciones, respuestas, revisión manual y conflictos de versión. Utilizan bases temporales separadas de los datos de la aplicación.

## API y alcance local

La documentación interactiva de la API se encuentra en [Swagger local](http://127.0.0.1:8000/docs). Las respuestas públicas omiten hashes, contraseñas y soluciones de preguntas. Las escrituras llevan una revisión de datos; un conflicto devuelve HTTP 409 y permite actualizar antes de reintentar.

La aplicación se ejecuta localmente en `127.0.0.1`, con autenticación y autorización por rol en la API. Las sesiones caducan a las ocho horas y se revocan al cerrar sesión, desactivar la cuenta o restaurar un respaldo. La duración de los exámenes es orientativa; no implementa un temporizador de examen supervisado. Para publicar fuera del equipo se necesita configurar HTTPS, despliegue y protección de los accesos de demostración.

## Funciones completas de la web

- **Acceso por roles:** administrador gestiona todos los registros; docente administra actividades de sus cursos; estudiante entrega trabajos y responde evaluaciones, con acceso solo a sus resultados.
- **Gestión de registros:** editar nombres, correos, sección o especialidad; renombrar cursos y cambiar su docente; desactivar o reactivar cursos y usuarios sin eliminar el historial. El administrador principal permanece activo.
- **Planificación:** seleccionar curso, unidad, sesión y evaluación desde Tareas o Evaluaciones. Crear unidades y sesiones con fecha y tema. La asistencia se registra por sesión y se puede corregir.
- **Evaluaciones personalizadas:** añadir preguntas de verdadero/falso, respuesta corta, opción múltiple y abiertas; definir puntos, respuestas correctas y criterios. La revisión manual permite puntuar todas las abiertas en una sola operación.
- **Reportes:** consultar asistencia, tareas y exámenes pendientes, revisiones pendientes y promedios; exportar CSV o PDF. Cada informe respeta el alcance del usuario. Los exámenes se normalizan a 20 puntos y se excluyen notas pendientes de revisión.
- **Respaldos:** el administrador descarga un ZIP con SQLite, entregas y manifiesto SHA-256. Al restaurar se validan rutas, integridad y relaciones; se conserva una copia previa en `datos/respaldos/` y se cierran las sesiones. Límite del respaldo: 250 MB. Los archivos antiguos se conservan localmente para facilitar la recuperación.

Los permisos se verifican en el servidor incluso si alguien intenta llamar directamente a los endpoints. Las migraciones añaden el estado activo a bases anteriores sin reiniciar los datos.

El frontend utiliza componentes funcionales y hooks de React. La POO se aplica en el dominio Python, los servicios, la persistencia y los exportadores; no es correcto afirmar que cada línea de JavaScript sea POO.

La [guía para exposición en PDF](output/pdf/Guia_POO_Sistema_Academico.pdf) y la [arquitectura detallada](docs/ARQUITECTURA_POO.md) explican el diseño y un recorrido para demostrarlo.
