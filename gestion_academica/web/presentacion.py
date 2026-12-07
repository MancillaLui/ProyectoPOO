"""Representaciones públicas de las entidades para la interfaz React."""
from urllib.parse import urlencode

from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaOpcionMultiple
from ..modelos.usuarios import Administrador, Docente, Estudiante
from ..servicios.seguridad import PoliticaAcceso


# POO: transforma entidades a datos públicos y utiliza un almacén recibido por constructor.
class PresentacionAcademica:
    def __init__(self, archivos):
        self.archivos = archivos

    def estudiante(self, estudiante):
        return {
            "codigo": estudiante.codigo_institucional, "nombre": estudiante.nombre,
            "apellido": estudiante.apellido, "correo": estudiante.correo,
            "grado": estudiante.grado, "seccion": estudiante.seccion,
            "activo": estudiante.activo,
            "cursos": [c.id_curso for c in estudiante.ver_cursos()],
        }

    def docente(self, docente):
        return {
            "codigo": docente.codigo_institucional, "nombre": docente.nombre,
            "apellido": docente.apellido, "correo": docente.correo,
            "especialidad": docente.especialidad, "cursos": [c.id_curso for c in docente.cursos],
            "activo": docente.activo,
        }

    def pregunta(self, pregunta):
        tipo = "corta"
        opciones = []
        if isinstance(pregunta, PreguntaVerdaderoFalso):
            tipo, opciones = "verdadero_falso", ["Verdadero", "Falso"]
        if isinstance(pregunta, PreguntaOpcionMultiple):
            tipo, opciones = "multiple", pregunta.opciones
        if pregunta.requiere_revision_manual():
            tipo = "abierta"
        return {
            "codigo": pregunta.id_pregunta, "enunciado": pregunta.enunciado,
            "puntaje": pregunta.puntaje, "tipo": tipo, "opciones": opciones,
            "criterio": getattr(pregunta, "criterio_evaluacion", ""),
        }

    def examen(self, examen, sistema):
        return {
            "codigo": examen.id_examen, "titulo": examen.titulo, "duracion": examen.duracion_minutos,
            "maximo": sum(p.puntaje for p in examen.preguntas),
            "preguntas": [self.pregunta(p) for p in examen.preguntas],
            "rendiciones": [{
                "codigo": r.id_rendicion, "estudiante": r.estudiante.codigo_institucional,
                "nota": r.nota_final, "revisada": sistema.esta_revisada(r),
                "fecha": r.fecha_inicio.isoformat(),
                "respuestas": [{"pregunta": a.pregunta.id_pregunta, "texto": a.respuesta_texto,
                                "puntaje": a.puntaje_obtenido} for a in r.respuestas],
            } for r in examen.rendiciones],
        }

    def tarea(self, tarea, curso, unidad=None, sesion=None):
        entregas = []
        for entrega in tarea.entregas:
            parametros = urlencode({"curso": curso.id_curso, "tarea": tarea.id_tarea, "entrega": entrega.id_entrega,
                                    "unidad_id": unidad.id_unidad if unidad else 'U1',
                                    "sesion_id": sesion.id_sesion if sesion else 'S1'})
            entregas.append({
                "codigo": entrega.id_entrega, "estudiante": entrega.estudiante.codigo_institucional,
                "archivo": self.archivos.nombre_original(entrega.archivo_enviado),
                "descarga": f"/api/archivos?{parametros}" if self.archivos.disponible(entrega.archivo_enviado) else None,
                "fecha": entrega.fecha_entrega.isoformat() if entrega.fecha_entrega else None,
                "estado": entrega.estado_entrega, "nota": entrega.nota, "observaciones": entrega.observaciones,
            })
        return {"codigo": tarea.id_tarea, "titulo": tarea.titulo, "descripcion": tarea.descripcion,
                "fecha_limite": tarea.fecha_limite.isoformat(), "entregas": entregas}

    def contenido_sesion(self, sesion, curso, unidad, sistema, usuario):
        tareas = [self.tarea(t, curso, unidad, sesion) for t in sesion.tareas]
        examenes = [self.examen(e, sistema) for e in sesion.examenes]
        asistencias = [{"estudiante": a.estudiante.codigo_institucional, "estado": a.estado,
                        "fecha": a.fecha.isoformat()} for a in sesion.asistencias]
        if isinstance(usuario, Estudiante):
            for tarea in tareas:
                tarea['entregas'] = [e for e in tarea['entregas'] if e['estudiante'] == usuario.codigo_institucional]
            for examen in examenes:
                examen['rendiciones'] = [r for r in examen['rendiciones'] if r['estudiante'] == usuario.codigo_institucional]
            asistencias = [a for a in asistencias if a['estudiante'] == usuario.codigo_institucional]
        return {'codigo': sesion.id_sesion, 'tema': sesion.tema, 'fecha': sesion.fecha.isoformat(),
                'tareas': tareas, 'examenes': examenes, 'asistencias': asistencias}

    def estado(self, sistema, usuario=None):
        usuario = usuario or sistema._administrador
        cursos = []
        permitidos = PoliticaAcceso.cursos(sistema, usuario)
        for curso in permitidos:
            unidades = [{'codigo': u.id_unidad, 'titulo': u.titulo,
                         'sesiones': [self.contenido_sesion(s, curso, u, sistema, usuario) for s in u.sesiones]}
                        for u in curso.unidades]
            sesion = next((s for u in unidades for s in u['sesiones']), None)
            cursos.append({
                "codigo": curso.id_curso, "nombre": curso.nombre, "grado": curso.grado,
                "activo": curso.activo, "detalle_unidades": unidades,
                "docente": curso.docente.codigo_institucional if curso.docente else None,
                "estudiantes": [e.codigo_institucional for e in curso.estudiantes if not isinstance(usuario, Estudiante) or e is usuario],
                "unidades": len(curso.unidades), "sesiones": sum(len(u.sesiones) for u in curso.unidades),
                "unidad": curso.unidades[0].titulo, "sesion": sesion,
                "asistencias": sesion['asistencias'] if sesion else [],
                "tareas": sesion['tareas'] if sesion else [],
                "examen": sesion['examenes'][0] if sesion and sesion['examenes'] else None,
            })
        estudiantes = sistema.estudiantes if isinstance(usuario, Administrador) else (
            [usuario] if isinstance(usuario, Estudiante) else
            [e for e in sistema.estudiantes if any(e in c.estudiantes for c in permitidos)])
        docentes = sistema.docentes if isinstance(usuario, Administrador) else [d for d in sistema.docentes if any(c.docente is d for c in permitidos)]
        return {
            "usuario": {"codigo": usuario.codigo_institucional, "nombre": usuario.nombre,
                        "apellido": usuario.apellido, "rol": type(usuario).__name__},
            "revision": sistema._revision,
            "curso_activo": sistema.curso.id_curso if sistema.curso in permitidos else (cursos[0]["codigo"] if cursos else None),
            "administrador": {"nombre": sistema._administrador.nombre, "apellido": sistema._administrador.apellido},
            "estudiantes": [self.estudiante(e) for e in estudiantes],
            "docentes": [self.docente(d) for d in docentes], "cursos": cursos,
        }
