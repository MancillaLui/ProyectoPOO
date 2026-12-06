"""Genera la guía de exposición con ReportLab. Ejecutar desde la raíz del repo."""
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

RAIZ = Path(__file__).resolve().parents[1]
SALIDA = RAIZ / 'output/pdf/Guia_POO_Sistema_Academico.pdf'
ESTILOS = getSampleStyleSheet()
ESTILOS.add(ParagraphStyle('TextoAula', fontName='Helvetica', fontSize=10, leading=15, spaceAfter=11, textColor=colors.HexColor('#33465e')))
ESTILOS.add(ParagraphStyle('CeldaAula', parent=ESTILOS['TextoAula'], fontSize=8.5, leading=12, spaceAfter=0))
ESTILOS['Heading1'].textColor = colors.HexColor('#142d50')
ESTILOS['Heading2'].textColor = colors.HexColor('#268777')


def texto(valor, estilo='TextoAula'):
    return Paragraph(escape(valor), ESTILOS[estilo])


def tabla(filas, anchos=(140, 355)):
    celdas = [[texto(str(c), 'CeldaAula') for c in fila] for fila in filas]
    t = Table(celdas, colWidths=anchos, repeatRows=1, hAlign='LEFT')
    t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#dfebf2')),
                           ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                           ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f6fa')]),
                           ('LEFTPADDING', (0, 0), (-1, -1), 9), ('RIGHTPADDING', (0, 0), (-1, -1), 9),
                           ('TOPPADDING', (0, 0), (-1, -1), 8), ('BOTTOMPADDING', (0, 0), (-1, -1), 8)]))
    return t


def generar():
    contenido = []
    def pagina(numero, titulo, parrafos, filas=None):
        if contenido:
            contenido.append(PageBreak())
        contenido.extend([texto(f'GUÍA DE EXPOSICIÓN / {numero:02}', 'Heading2'), texto(titulo, 'Heading1'), Spacer(1, 14)])
        contenido.extend(texto(p) for p in parrafos)
        if filas:
            contenido.extend([Spacer(1, 10), tabla(filas)])

    pagina(1, 'Aula: sistema de gestión académica', [
        'Proyecto del curso de Programación Orientada a Objetos. Versión web con React, FastAPI y SQLite. Guía actualizada al 6 de diciembre de 2026.',
        'El sistema organiza usuarios, cursos, unidades, sesiones, asistencia, tareas, entregas y evaluaciones. La base inicial contiene 100 estudiantes ficticios, 10 docentes, 10 cursos y 400 matrículas.',
        'La idea central para la exposición: los objetos representan entidades académicas y colaboran mediante métodos. React muestra los datos; Python mantiene las reglas del dominio y los repositorios conservan sus relaciones en SQLite.',
        'El proyecto combina paradigmas por capa: POO en Python y componentes funcionales con hooks en React. No es preciso afirmar que toda la aplicación está escrita exclusivamente con clases.',
    ], [('Contenido de la guía', 'Recorrido'), ('Carpetas y archivos', 'Entradas, modelos, servicios, persistencia, API, frontend y pruebas.'),
         ('Principios de POO', 'Encapsulamiento, herencia, abstracción, composición y polimorfismo.'),
         ('Demostración', 'Acceso por roles, planificación, evaluación, reportes y respaldos.')])

    pagina(2, 'Arquitectura y flujo de una operación', [
        'El usuario realiza una acción en React. El cliente envía una solicitud HTTP. La API verifica la sesión, el rol, el curso y la revisión de datos. SistemaAcademico coordina el caso de uso, los objetos aplican las reglas y el repositorio guarda el resultado en una transacción.',
        'La respuesta contiene una representación pública del estado autorizado. Nunca incluye contraseñas, hashes ni respuestas correctas. Un estudiante recibe solo sus entregas, asistencias y rendiciones.',
        'Ejemplo: entregar una tarea crea un EntregaTarea asociado al Estudiante y a la Tarea. enviar() determina si la entrega llegó a tiempo. Al calificar, el objeto valida el rango de 0 a 20.',
    ], [('Carpeta', 'Responsabilidad'), ('gestion_academica/modelos', 'Entidades y comportamiento académico.'),
         ('gestion_academica/servicios', 'Coordinación, permisos, evaluaciones, informes y recuperación.'),
         ('gestion_academica/persistencia', 'Esquema SQLite y reconstrucción del grafo de objetos.'),
         ('gestion_academica/web', 'Contratos, rutas HTTP, archivos y presentación autorizada.'),
         ('frontend/src', 'Pantallas, formularios, navegación y estilos.'),
         ('interfaz, tests y docs', 'Tkinter opcional, verificación y material explicativo.')])

    pagina(3, 'Entradas y modelos de usuarios', [
        'sistema_educativo.py mantiene las importaciones públicas y llama al iniciador. __main__.py interpreta las opciones de arranque y elige web, escritorio o demostración. demo.py ilustra la colaboración de objetos desde la consola. Los archivos __init__.py definen paquetes y exportaciones.',
        'usuarios.py importa ABC, date, las actividades, evaluaciones y Credencial. TYPE_CHECKING y las anotaciones pospuestas permiten declarar relaciones con Curso y SesionClase sin crear importaciones circulares.',
        'Usuario concentra identidad, nombre, correo, credencial y estado activo. Docente, Estudiante y Administrador heredan sus datos y añaden responsabilidades. La clase Usuario hereda de ABC, pero no exige un método abstracto; Pregunta sí lo hace.',
        'credencial.py usa hashlib, hmac y secrets para PBKDF2-HMAC-SHA256, una sal individual y comparación segura. Usuario contiene una Credencial: es composición. La contraseña original no se almacena.',
    ], [('Clase', 'Ejemplo de responsabilidad'), ('Usuario', 'autenticar(), actualizar(), cambiar_contrasenia() y establecer_activo().'),
         ('Docente', 'Crear tareas y exámenes, registrar asistencia y publicar material.'),
         ('Estudiante', 'Consultar cursos, entregar tareas y rendir evaluaciones.'),
         ('Administrador', 'Registrar usuarios, asignar docentes y matricular estudiantes.'),
         ('Credencial', 'Crear, verificar y reconstruir el hash de la contraseña.')])

    pagina(4, 'Modelos académicos y actividades', [
        'academico.py importa date y declara relaciones académicas mediante TYPE_CHECKING. Curso crea sus UnidadTematica; cada unidad crea sus SesionClase. Esta propiedad y ciclo de construcción muestran composición.',
        'Curso se relaciona con un docente y estudiantes existentes: son asociaciones. Al cambiar al docente, el curso se retira de la colección del profesor anterior y se añade al nuevo.',
        'actividades.py define asistencia, materiales, tareas y entregas. Importa utilidades de fechas, rutas y referencias de tipos. Los estados y notas pertenecen a los objetos; la interfaz no decide por sí misma si una entrega es tardía o si una nota es válida.',
        'El encapsulamiento utiliza atributos internos, propiedades de consulta y métodos para modificar el estado. Las colecciones se devuelven como copias; el prefijo de guion bajo expresa acceso interno por convención de Python.',
    ], [('Entidad', 'Datos y colaboración'), ('Curso', 'Código, nombre, grado, docente, estudiantes y unidades; puede desactivarse sin borrar historia.'),
         ('UnidadTematica', 'Título, orden y sesiones propias.'), ('SesionClase', 'Fecha, tema, asistencias, materiales, tareas y exámenes.'),
         ('Asistencia / MaterialDidactico', 'Estado de asistencia y referencia a un recurso educativo.'),
         ('Tarea / EntregaTarea', 'Instrucciones, fecha límite, archivo entregado, estado, nota y observaciones.')])

    pagina(5, 'Evaluaciones: abstracción y polimorfismo', [
        'preguntas.py importa ABC y abstractmethod. Pregunta declara evaluar(respuesta) como operación abstracta. Cada subclase implementa una regla distinta.',
        'evaluaciones.py, dentro de modelos, importa datetime y Pregunta. Examen contiene preguntas y rendiciones; RendicionExamen contiene respuestas, aplica corrección automática y acumula los puntos. RespuestaEstudiante enlaza la pregunta con el texto y el puntaje obtenido.',
        'El polimorfismo aparece cuando calificar_automatico() llama a pregunta.evaluar() sin preguntar cómo se implementa cada tipo. La revisión manual asigna puntos a las abiertas y vuelve a calcular el total.',
        'servicios/evaluaciones.py define FabricaPreguntas. Importa isfinite y los cuatro tipos concretos. Valida enunciados, puntos, opciones y solución antes de construir los objetos. La web puede crear un examen con varias preguntas abiertas y revisarlas juntas.',
    ], [('Tipo', 'Regla de evaluación'), ('PreguntaVerdaderoFalso', 'Compara el valor verdadero/falso.'),
         ('PreguntaRespuestaCorta', 'Compara el texto normalizado.'), ('PreguntaOpcionMultiple', 'Compara la opción elegida con la correcta.'),
         ('PreguntaAbierta', 'Requiere criterio y revisión del docente; no recibe puntos automáticamente.')])

    pagina(6, 'Servicios y transacciones', [
        'sistema_academico.py importa las entidades, fechas y operacion_persistente. SistemaAcademico coordina matrículas, registros, edición, actividades y calificación. No depende de React ni de controles de Tkinter.',
        'El contexto incluye curso, unidad_id, sesion_id y examen_id. La API comprueba que cada registro pertenezca al anterior. Las operaciones antiguas pueden omitirlos y utilizar el primer elemento disponible.',
        'transacciones.py utiliza un decorador y una instantánea del grafo. EstadoObjetos permite recuperar atributos y referencias originales si falla una operación o el guardado. No basta con cambiar una variable local: las relaciones entre objetos también deben recuperarse.',
        'datos_ejemplo.py define GeneradorDatosEjemplo y utiliza entidades y fechas para producir el escenario ficticio una sola vez. La apertura posterior recupera SQLite.',
    ], [('Servicio', 'Uso de POO'), ('SistemaAcademico', 'Fachada de casos de uso; coordina objetos con responsabilidades propias.'),
         ('EstadoObjetos', 'Encapsula la captura y recuperación de estado en memoria.'),
         ('GeneradorDatosEjemplo', 'Construye un grafo coherente de usuarios y cursos.'),
         ('FabricaPreguntas', 'Construye distintas implementaciones de una abstracción común.')])

    pagina(7, 'Persistencia y acceso por roles', [
        'conexion.py importa sqlite3, Path y contextmanager. BaseDatos localiza el archivo, abre conexiones y activa claves foráneas. Las migraciones detectan columnas existentes antes de añadir activo; así una base anterior conserva sus datos.',
        'repositorios.py importa entidades, fechas, JSON y BaseDatos. Los repositorios de usuarios, estructura académica, actividades y evaluaciones reconstruyen objetos compartidos: la misma instancia de Estudiante aparece en su matrícula y en sus entregas.',
        'RepositorioSistema confirma el grafo dentro de una transacción y compara la revisión. Una escritura basada en una versión antigua produce un conflicto; la web actualiza los datos y permite revisar el formulario.',
        'seguridad.py importa hashlib, secrets, time, los roles y BaseDatos. ServicioAutenticacion mantiene tokens aleatorios cuyo hash se guarda en SQLite. PoliticaAcceso expresa permisos a partir del tipo de usuario. ErrorAcceso comunica el resultado sin depender de FastAPI.',
    ], [('Rol', 'Alcance'), ('Administrador', 'Gestión de todos los registros, planificación, evaluación, informes y respaldos.'),
         ('Docente', 'Actividades, asistencia, corrección e informes de sus cursos.'),
         ('Estudiante', 'Sus cursos, sus entregas, sus respuestas y sus resultados.'),
         ('Sesión de acceso', 'Cookie HttpOnly, SameSite=Strict, caducidad de ocho horas y revocación al salir o restaurar.')])

    pagina(8, 'API, archivos, informes y respaldos', [
        'web/api.py importa FastAPI, contratos de esquemas, servicios, presentación y archivos. ApiAcademica recarga el sistema, verifica permisos y revisiones, valida el contexto y delega operaciones. RLock coordina las solicitudes del proceso local.',
        'web/esquemas.py importa Pydantic, date y tipos: define los campos aceptados y valida valores antes del caso de uso. web/presentacion.py transforma objetos en JSON y filtra por usuario. web/archivos.py usa Path, expresiones regulares y UUID para almacenar archivos de hasta 25 MB con nombres seguros. servidor.py inicia Uvicorn y el navegador.',
        'servicios/reportes.py importa csv, flujos en memoria y ReportLab. ReporteAcademico calcula pendientes y promedios. ExportadorCSV y ExportadorPDF comparten exportar(): la API elige un objeto por formato y utiliza el mismo contrato.',
        'servicios/respaldos.py usa ZIP, SHA-256, SQLite, rutas y temporales. GestorRespaldos verifica rutas, tamaño, manifiesto, integridad y relaciones antes de restaurar. Guarda una copia previa y sustituye datos con una transacción y revisión optimista. Se cierran las sesiones.',
    ], [('Regla del informe', 'Interpretación'), ('Asistencia', 'Último registro por sesión; no registrar asistencia no equivale a ausencia.'),
         ('Notas', 'Última entrega o intento. Solo se promedian trabajos ya calificados o revisados.'),
         ('Escala', 'Los puntos de los exámenes se convierten proporcionalmente a 20.'),
         ('Respaldo', 'SQLite y archivos existentes, con manifiesto de integridad. Límite: 250 MB.')])

    pagina(9, 'Interfaz web y escritorio opcional', [
        'React presenta la información con funciones y hooks. Sus componentes importan useState/useEffect, iconos lucide-react, utilidades HTTP y componentes compartidos. No se utiliza React para decidir reglas académicas ni conceder permisos.',
        'La interfaz Tkinter se mantiene como demostración de escritorio mediante --escritorio. aplicacion.py coordina ventana y servicio; tema.py define estilos; componentes.py encapsula controles y validación; vistas.py presenta los módulos académicos; directorios.py muestra los registros. Importan Tkinter y el servicio o utilidades gráficas según su función.',
    ], [('Archivo del frontend', 'Responsabilidad'), ('main.jsx', 'Punto de montaje de React y carga de fuentes/estilos.'),
         ('App.jsx', 'Navegación, estado de sesión, contexto académico y coordinación de guardados.'),
         ('screens.jsx', 'Inicio, cursos, docentes, estudiantes, tareas y resultados.'),
         ('components.jsx', 'Diálogos, formularios, selectores, búsqueda y paginación.'),
         ('formularios.jsx', 'Descriptores de campos y transformación a contratos de la API.'),
         ('advanced.jsx', 'Acceso, editor de exámenes, planificación, gestión, reportes y respaldos.'),
         ('api.js / styles.css', 'Solicitudes HTTP, utilidades de formato y presentación visual.'),
         ('vite.config.js / package.json', 'Compilación, proxy local y dependencias npm.')])

    pagina(10, 'Preparación y demostración del proyecto', [
        'Preparación inicial en PowerShell: python -m venv .venv; instalar requirements.txt con el Python del entorno; ejecutar npm.cmd --prefix frontend ci y npm.cmd --prefix frontend run build. Ejecutar cada comando por separado según README.md.',
        'Arranque habitual: python sistema_educativo.py. Abre http://127.0.0.1:8000. El comando reutiliza .venv si corresponde. Para cerrar el servidor: Ctrl+C en su terminal.',
        'Accesos iniciales: ADM001, DOC001 y EST001; contraseña AulaDemo2026. Los docentes van de DOC001 a DOC010 y los estudiantes de EST001 a EST100. Para una demostración, elegir un estudiante matriculado en el curso del docente.',
        'Pruebas: .venv/Scripts/python.exe -m unittest discover -s tests -v. Los módulos cubren dominio, formularios, persistencia, API y funciones completas. Usan bases temporales, no la base de trabajo.',
    ], [('Paso', 'Qué mostrar y explicar'), ('1. Acceso y directorios', 'Usuarios heredados de Usuario; datos ficticios y permisos por rol.'),
         ('2. Gestión de registros', 'Editar, cambiar docente y desactivar sin eliminar historial.'),
         ('3. Planificación', 'Crear unidad y sesión: composición y pertenencia al curso.'),
         ('4. Evaluación', 'Crear varios tipos de pregunta: abstracción, fábrica y polimorfismo.'),
         ('5. Trabajo del estudiante', 'Entrar como alumno, adjuntar archivo y responder preguntas.'),
         ('6. Revisión y reportes', 'Corregir como docente; exportar informe y explicar promedios.'),
         ('7. Recuperación', 'Descargar respaldo; demostrar restauración solo con datos de práctica.')])

    pagina(11, 'Preguntas para sustentar la exposición', [
        '¿Dónde se usa la herencia? En Docente, Estudiante y Administrador, que comparten Usuario; y en los cuatro tipos de Pregunta.',
        '¿Dónde se usa el polimorfismo? En evaluar(): la misma llamada ejecuta reglas distintas según la subclase. También los exportadores CSV y PDF comparten el método exportar mediante un contrato de comportamiento.',
        '¿Por qué separar capas? Para que cambiar una pantalla no obligue a reescribir la calificación; y para que la misma lógica se use desde web, escritorio o pruebas.',
        '¿La base de datos es POO? SQLite es relacional. Los repositorios traducen sus filas al grafo de objetos y conservan sus identidades y relaciones.',
        '¿Qué ocurre si falla el guardado? La transacción evita confirmar datos incompletos y la instantánea recupera los objetos en memoria. La revisión optimista detecta escrituras desde otra ventana.',
        '¿Cómo se protege la información? La API autentica y autoriza cada solicitud. Ocultar botones en React ayuda a la interfaz, pero la protección efectiva está en Python.',
        '¿Está listo para publicarse en Internet? Esta entrega funciona localmente. Un despliegue público exige HTTPS, configuración del servidor y tratamiento de las cuentas de demostración. La duración de los exámenes es informativa.',
        'La explicación extensa por archivo, las rutas HTTP y los diagramas Mermaid se mantienen en docs/ARQUITECTURA_POO.md. README.md contiene los comandos de instalación y uso.',
    ])

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    documento = SimpleDocTemplate(str(SALIDA), pagesize=A4, rightMargin=50, leftMargin=50,
                                 topMargin=55, bottomMargin=50, title='Aula - Guía de POO y exposición', author='Proyecto académico Aula')
    def marco(canvas, doc):
        canvas.setStrokeColor(colors.HexColor('#d8e3ed'))
        canvas.line(50, 40, 545, 40)
        canvas.setFillColor(colors.HexColor('#64748b')); canvas.setFont('Helvetica', 8)
        canvas.drawString(50, 27, 'AULA / PROGRAMACIÓN ORIENTADA A OBJETOS')
        canvas.drawRightString(545, 27, str(doc.page))
    documento.build(contenido, onFirstPage=marco, onLaterPages=marco)
    print(SALIDA)


if __name__ == '__main__':
    generar()
