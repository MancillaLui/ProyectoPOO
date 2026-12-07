"""Aplicación HTTP local que delega los casos de uso en el servicio de POO."""
from pathlib import Path
from threading import RLock
from urllib.parse import urlsplit
import sqlite3
from contextvars import ContextVar

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles

from ..persistencia.conexion import BaseDatos
from ..persistencia.repositorios import ConflictoRevision
from ..servicios.sistema_academico import SistemaAcademico
from .archivos import AlmacenArchivos
from .presentacion import PresentacionAcademica
from ..servicios.seguridad import ServicioAutenticacion, PoliticaAcceso, ErrorAcceso
from .esquemas import (
    DocenteNuevo, EstudianteNuevo, CursoNuevo, MatriculaNueva, AsistenciaNueva,
    TareaNueva, Calificacion, RespuestasNuevas, RevisionNueva,
    Acceso, UsuarioEditado, CursoEditado, Activacion, UnidadNueva, SesionNueva, ExamenNuevo,
)

contexto_http = ContextVar('contexto_http', default=('', '', 'GET'))


# POO: fachada HTTP que coordina servicios, presentación y almacenamiento.
class ApiAcademica:
    def __init__(self, ruta=None):
        self.ruta = Path(ruta) if ruta is not None else BaseDatos.RUTA_PREDETERMINADA
        self.bloqueo = RLock()
        self.archivos = AlmacenArchivos(self.ruta.parent / "entregas")
        self.presentacion = PresentacionAcademica(self.archivos)
        SistemaAcademico.abrir_persistente(self.ruta)
        self.autenticacion = ServicioAutenticacion(self.ruta)

    def usuario(self, sistema):
        return self.autenticacion.identificar(sistema, contexto_http.get()[0])

    def contexto(self, sistema, curso, unidad=None, sesion=None, examen=None):
        sistema._curso = self.buscar(sistema.cursos, 'id_curso', curso)
        if unidad:
            self.buscar(sistema.curso.unidades, 'id_unidad', unidad)
        sistema._unidad_id = unidad
        if sesion:
            self.buscar(sistema.unidad.sesiones, 'id_sesion', sesion)
        sistema._sesion_id = sesion
        if examen:
            self.buscar(sistema.sesion.examenes, 'id_examen', examen)
        sistema._examen_id = examen

    @staticmethod
    def buscar(objetos, atributo, codigo):
        for objeto in objetos:
            if getattr(objeto, atributo) == codigo:
                return objeto
        raise HTTPException(404, "El registro ya no está disponible. Actualiza los datos.")

    def estado(self):
        with self.bloqueo:
            sistema = SistemaAcademico.abrir_persistente(self.ruta)
            return self.presentacion.estado(sistema, self.usuario(sistema))

    def ejecutar(self, datos, accion, curso=None):
        with self.bloqueo:
            sistema = SistemaAcademico.abrir_persistente(self.ruta)
            usuario = self.usuario(sistema)
            _, ruta, metodo = contexto_http.get()
            c = self.buscar(sistema.cursos, 'id_curso', curso) if curso else None
            PoliticaAcceso.autorizar(sistema, usuario, ruta, metodo, c, getattr(datos, 'estudiante', None))
            if c and not c.activo:
                raise HTTPException(400, 'Reactiva el curso antes de modificar sus actividades.')
            codigo_estudiante = getattr(datos, 'estudiante', None)
            if codigo_estudiante:
                estudiante = self.buscar(sistema.estudiantes, 'codigo_institucional', codigo_estudiante)
                if not estudiante.activo:
                    raise HTTPException(400, 'El estudiante está desactivado.')
            if datos.revision != sistema._revision:
                raise HTTPException(409, "Los datos cambiaron. Se actualizaron en pantalla; revisa y vuelve a guardar.")
            if curso is not None:
                # Contexto aislado de esta solicitud. La operación confirma el curso junto con sus cambios.
                self.contexto(sistema, curso, datos.unidad_id, datos.sesion_id, datos.examen_id)
            accion(sistema)
            return self.presentacion.estado(sistema, usuario)


def crear_app(ruta=None, directorio_frontend=None):
    gestor = ApiAcademica(ruta)
    app = FastAPI(title="Aula · API académica", version="1.0.0")
    app.state.gestor = gestor

    @app.middleware("http")
    async def origen_local(request: Request, siguiente):
        origen = request.headers.get("origin")
        if origen and request.method not in ("GET", "HEAD", "OPTIONS"):
            url = urlsplit(origen)
            if url.hostname not in ("localhost", "127.0.0.1") or url.netloc not in (
                request.headers.get("host"), "localhost:5173", "127.0.0.1:5173",
            ):
                return JSONResponse({"detail": "Origen de solicitud no permitido."}, status_code=403)
        ruta_api = request.url.path.removeprefix('/api/')
        token_contexto = contexto_http.set((request.cookies.get(ServicioAutenticacion.COOKIE), ruta_api, request.method))
        try:
            if request.url.path.startswith('/api/') and ruta_api not in ('salud', 'acceso'):
                sistema = SistemaAcademico.abrir_persistente(gestor.ruta)
                gestor.usuario(sistema)
            respuesta = await siguiente(request)
        except (HTTPException, ErrorAcceso) as error:
            respuesta = JSONResponse({'detail': error.detail}, status_code=error.status_code)
        finally:
            contexto_http.reset(token_contexto)
        respuesta.headers["X-Content-Type-Options"] = "nosniff"
        respuesta.headers["Cache-Control"] = "no-store" if request.url.path.startswith("/api") else "no-cache"
        return respuesta

    @app.exception_handler(ErrorAcceso)
    async def error_acceso(_request, error):
        return JSONResponse({'detail': error.detail}, status_code=error.status_code)

    @app.post('/api/acceso')
    def iniciar_sesion(datos: Acceso):
        with gestor.bloqueo:
            sistema = SistemaAcademico.abrir_persistente(gestor.ruta)
            token, usuario = gestor.autenticacion.iniciar(sistema, datos.codigo, datos.contrasenia)
            respuesta = JSONResponse(gestor.presentacion.estado(sistema, usuario))
            respuesta.set_cookie(ServicioAutenticacion.COOKIE, token, httponly=True, samesite='strict', max_age=ServicioAutenticacion.DURACION)
            return respuesta

    @app.post('/api/salir')
    def cerrar_sesion():
        gestor.autenticacion.cerrar(contexto_http.get()[0])
        respuesta = JSONResponse({'mensaje': 'Sesión cerrada.'})
        respuesta.delete_cookie(ServicioAutenticacion.COOKIE)
        return respuesta

    @app.patch('/api/usuarios/{codigo}')
    def editar_usuario(codigo: str, datos: UsuarioEditado):
        def accion(s):
            gestor.buscar(s.usuarios, 'codigo_institucional', codigo)
            s.actualizar_usuario(codigo, datos.nombre, datos.apellido, datos.correo, datos.detalle)
        return gestor.ejecutar(datos, accion)

    @app.patch('/api/cursos/{codigo}')
    def editar_curso(codigo: str, datos: CursoEditado):
        return gestor.ejecutar(datos, lambda s: s.actualizar_curso(datos.nombre, gestor.buscar(s.docentes, 'codigo_institucional', datos.docente)), codigo)

    @app.patch('/api/activacion/{tipo}/{codigo}')
    def activar(tipo: str, codigo: str, datos: Activacion):
        if tipo not in ('usuario', 'curso'):
            raise HTTPException(404, 'Tipo de registro desconocido.')
        return gestor.ejecutar(datos, lambda s: s.activar_registro(tipo, codigo, datos.activo))

    @app.post('/api/unidades')
    def nueva_unidad(datos: UnidadNueva):
        return gestor.ejecutar(datos, lambda s: s.crear_unidad(datos.titulo), datos.curso)

    @app.post('/api/sesiones')
    def nueva_sesion(datos: SesionNueva):
        return gestor.ejecutar(datos, lambda s: s.crear_sesion(datos.tema, datos.fecha), datos.curso)

    @app.post('/api/examenes')
    def nuevo_examen(datos: ExamenNuevo):
        return gestor.ejecutar(datos, lambda s: s.crear_examen_personalizado(datos.titulo, datos.duracion, [p.model_dump() for p in datos.preguntas]), datos.curso)

    @app.get('/api/reportes')
    def reporte(curso: str | None = None, formato: str = 'json'):
        from ..servicios.reportes import ReporteAcademico, ExportadorCSV, ExportadorPDF
        with gestor.bloqueo:
            estado = gestor.estado()
            if curso and not any(c['codigo'] == curso for c in estado['cursos']):
                raise HTTPException(403, 'No tienes acceso al curso solicitado.')
            informe = ReporteAcademico()
            filas = informe.filas(estado, curso)
            if formato == 'json':
                return {'columnas': informe.COLUMNAS, 'filas': filas}
            exportadores = {'csv': (ExportadorCSV(), 'text/csv; charset=utf-8'),
                            'pdf': (ExportadorPDF(), 'application/pdf')}
            if formato not in exportadores:
                raise HTTPException(422, 'Elige json, csv o pdf.')
            # POO: polimorfismo por comportamiento; ambos objetos ofrecen exportar().
            exportador, mime = exportadores[formato]
            return Response(exportador.exportar(informe.COLUMNAS, filas), media_type=mime,
                            headers={'Content-Disposition': f'attachment; filename="informe-academico.{formato}"'})

    def autorizar_respaldo():
        sistema = SistemaAcademico.abrir_persistente(gestor.ruta)
        PoliticaAcceso.autorizar(sistema, gestor.usuario(sistema), 'respaldos', 'POST')

    @app.get('/api/respaldos')
    def respaldo():
        from ..servicios.respaldos import GestorRespaldos
        with gestor.bloqueo:
            autorizar_respaldo()
            contenido = GestorRespaldos(gestor.ruta, gestor.archivos).crear()
            return Response(contenido, media_type='application/zip',
                            headers={'Content-Disposition': 'attachment; filename="respaldo-aula.zip"'})

    @app.post('/api/respaldos/restaurar')
    def restaurar(revision: int = Form(..., ge=0), archivo: UploadFile = File(...)):
        from ..servicios.respaldos import GestorRespaldos
        try:
            with gestor.bloqueo:
                autorizar_respaldo()
                contenido = archivo.file.read(GestorRespaldos.LIMITE + 1)
                anterior = GestorRespaldos(gestor.ruta, gestor.archivos).restaurar(contenido, revision)
                respuesta = JSONResponse({'mensaje': 'Respaldo restaurado. Inicia sesión nuevamente.', 'copia_anterior': anterior})
                respuesta.delete_cookie(ServicioAutenticacion.COOKIE)
                return respuesta
        finally:
            archivo.file.close()

    @app.exception_handler(ConflictoRevision)
    async def conflicto_revision(_request, error):
        return JSONResponse({"detail": str(error)}, status_code=409)

    @app.exception_handler(ValueError)
    async def error_dominio(_request, error):
        return JSONResponse({"detail": str(error)}, status_code=400)

    @app.exception_handler(sqlite3.Error)
    async def error_base(_request, _error):
        return JSONResponse({"detail": "No se pudo acceder a SQLite. Inténtalo nuevamente."}, status_code=503)

    @app.exception_handler(RequestValidationError)
    async def error_entrada(_request, error):
        campos = [{"campo": str(e["loc"][-1]), "mensaje": e["msg"]} for e in error.errors()]
        return JSONResponse({"detail": "Revisa los campos y sus valores.", "campos": campos}, status_code=422)

    @app.get("/api/estado")
    def estado():
        return gestor.estado()

    @app.get("/api/salud")
    def salud():
        return {"estado": "disponible", "aplicacion": "aula", "version": "1.0.0"}

    @app.post("/api/docentes")
    def docente(datos: DocenteNuevo):
        return gestor.ejecutar(datos, lambda s: s.registrar_docente(
            datos.codigo, datos.nombre, datos.apellido, datos.correo, datos.contrasenia, datos.especialidad
        ))

    @app.post("/api/cursos")
    def curso(datos: CursoNuevo):
        return gestor.ejecutar(datos, lambda s: s.crear_curso(
            datos.codigo, datos.nombre, datos.grado, datos.unidad, datos.tema,
            gestor.buscar(s.docentes, "codigo_institucional", datos.docente),
        ))

    @app.post("/api/estudiantes")
    def estudiante(datos: EstudianteNuevo):
        return gestor.ejecutar(datos, lambda s: s.matricular_estudiante(
            datos.codigo, datos.nombre, datos.apellido, datos.correo, datos.contrasenia, datos.seccion
        ), datos.curso)

    @app.post("/api/matriculas")
    def matricula(datos: MatriculaNueva):
        return gestor.ejecutar(datos, lambda s: s.matricular_existente(
            gestor.buscar(s.estudiantes, "codigo_institucional", datos.estudiante)
        ), datos.curso)

    @app.post("/api/asistencias")
    def asistencia(datos: AsistenciaNueva):
        return gestor.ejecutar(datos, lambda s: s.registrar_asistencia(
            s.buscar_estudiante(datos.estudiante), datos.estado
        ), datos.curso)

    @app.post("/api/tareas")
    def tarea(datos: TareaNueva):
        return gestor.ejecutar(datos, lambda s: s.crear_tarea(datos.titulo, datos.descripcion, datos.fecha_limite), datos.curso)

    @app.patch("/api/entregas/calificacion")
    def calificar(datos: Calificacion):
        def accion(s):
            tarea = gestor.buscar(s.sesion.tareas, "id_tarea", datos.tarea)
            entrega = gestor.buscar(tarea.entregas, "id_entrega", datos.entrega)
            s.calificar_entrega(entrega, datos.nota, datos.observaciones)
        return gestor.ejecutar(datos, accion, datos.curso)

    @app.post("/api/entregas")
    def entregar(curso: str = Form(...), tarea: str = Form(...), estudiante: str = Form(...),
                 revision: int = Form(..., ge=0), archivo: UploadFile = File(...),
                 unidad_id: str | None = Form(None), sesion_id: str | None = Form(None)):
        datos = MatriculaNueva(revision=revision, curso=curso, estudiante=estudiante, unidad_id=unidad_id, sesion_id=sesion_id)
        referencia = None
        try:
            referencia = gestor.archivos.guardar(archivo)
            return gestor.ejecutar(datos, lambda s: s.entregar_tarea(
                gestor.buscar(s.sesion.tareas, "id_tarea", tarea), estudiante, referencia
            ), curso)
        except Exception:
            if referencia:
                gestor.archivos.eliminar(referencia)
            raise
        finally:
            archivo.file.close()

    @app.post("/api/examenes/respuestas")
    def responder(datos: RespuestasNuevas):
        return gestor.ejecutar(datos, lambda s: s.responder_examen(datos.estudiante, datos.respuestas), datos.curso)

    @app.patch("/api/examenes/revision")
    def revisar(datos: RevisionNueva):
        def accion(s):
            rendicion = gestor.buscar(s.examen.rendiciones, 'id_rendicion', datos.rendicion)
            if datos.puntajes is not None:
                s.revisar_abiertas(rendicion, datos.puntajes)
            elif datos.puntaje is not None:
                abiertas = [r for r in rendicion.respuestas if r.pregunta.requiere_revision_manual()]
                if len(abiertas) != 1:
                    raise ValueError('Califica todas las preguntas abiertas.')
                s.revisar_abiertas(rendicion, {abiertas[0].pregunta.id_pregunta: datos.puntaje})
            else:
                raise ValueError('Indica los puntajes de revisión.')
        return gestor.ejecutar(datos, accion, datos.curso)

    @app.get("/api/archivos")
    def descargar(curso: str, tarea: str, entrega: str, unidad_id: str | None = None, sesion_id: str | None = None):
        with gestor.bloqueo:
            s = SistemaAcademico.abrir_persistente(gestor.ruta)
            gestor.contexto(s, curso, unidad_id, sesion_id)
            usuario = gestor.usuario(s)
            PoliticaAcceso.autorizar(s, usuario, 'archivos', 'GET', s.curso)
            t = gestor.buscar(s.sesion.tareas, "id_tarea", tarea)
            e = gestor.buscar(t.entregas, "id_entrega", entrega)
            from ..modelos.usuarios import Estudiante
            if isinstance(usuario, Estudiante) and e.estudiante is not usuario:
                raise HTTPException(403, 'Solo puedes descargar tus propias entregas.')
            if not gestor.archivos.disponible(e.archivo_enviado):
                raise HTTPException(404, "Esta entrega es una referencia local o de ejemplo sin archivo descargable.")
            return FileResponse(e.archivo_enviado, filename=gestor.archivos.nombre_original(e.archivo_enviado), media_type="application/octet-stream")

    raiz = Path(directorio_frontend) if directorio_frontend else Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if raiz.is_dir():
        app.mount("/", StaticFiles(directory=raiz, html=True), name="frontend")
    return app
