# Sistema de gestión académica

Aplicación web de gestión académica con React, una API FastAPI en Python y SQLite. Los modelos, servicios y repositorios implementan la lógica mediante programación orientada a objetos (POO). La interfaz incluye estudiantes, docentes, cursos, asistencia, tareas y evaluaciones.

La [documentación completa en Markdown](docs/DOCUMENTACION_COMPLETA.md) reúne instalación, manual por rol, explicación de carpetas y archivos, importaciones, POO, diagramas, API, base de datos y pruebas.

Para preparar la exposición del curso, consulta la [guía de POO con ejemplos y comentarios del código](docs/GUIA_EXPOSICION_POO.md).

## Funcionalidades

- **Usuarios y matrícula.** El administrador registra usuarios, asigna docentes a cursos y matricula estudiantes.
- **Organización de los cursos.** Cada curso se divide en unidades temáticas, que a su vez contienen sesiones de clase.
- **Actividades por sesión.** El docente registra asistencia, publica referencias a materiales didácticos y crea tareas y exámenes.
- **Entregas y calificaciones.** El sistema compara la fecha de entrega con la fecha límite para marcar entregas tardías. Las tareas se califican de 0 a 20 y pueden incluir observaciones.
- **Evaluación de exámenes.** Las preguntas de verdadero o falso, opción múltiple y respuesta corta se califican automáticamente. Las preguntas abiertas se califican de forma manual. La nota del examen es la suma de los puntajes obtenidos.

## Cómo ejecutar el proyecto en Windows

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
