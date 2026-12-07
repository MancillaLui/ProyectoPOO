"""Mapeo explícito entre registros relacionales y el grafo de objetos del dominio."""
from datetime import date, datetime
import json
import sqlite3

from .conexion import BaseDatos
from ..modelos.academico import Curso, UnidadTematica, SesionClase
from ..modelos.actividades import Asistencia, MaterialDidactico, Tarea, EntregaTarea
from ..modelos.credencial import Credencial
from ..modelos.evaluaciones import Examen, RendicionExamen, RespuestaEstudiante
from ..modelos.preguntas import (
    PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaOpcionMultiple, PreguntaAbierta,
)
from ..modelos.usuarios import Administrador, Docente, Estudiante


# POO: repositorio; traduce filas a los tipos concretos de Usuario y viceversa.
class RepositorioUsuarios:
    def guardar(self, conexion, usuarios):
        for u in usuarios:
            conexion.execute("INSERT INTO usuarios VALUES (?,?,?,?,?,?,?,?,?,?,?)", (
                u.codigo_institucional, type(u).__name__, u.nombre, u.apellido, u.correo,
                u.credencial_hash, getattr(u, "especialidad", None), getattr(u, "grado", None),
                getattr(u, "seccion", None), getattr(u, "nivel_acceso", None), int(u.activo),
            ))

    def cargar(self, conexion):
        usuarios = {}
        for r in conexion.execute("SELECT * FROM usuarios ORDER BY rowid"):
            argumentos = (r["codigo"], r["nombre"], r["apellido"], r["correo"], Credencial.desde_hash(r["credencial"]))
            clases = {"Administrador": (Administrador, (r["nivel"],)),
                      "Docente": (Docente, (r["especialidad"],)),
                      "Estudiante": (Estudiante, (r["grado"], r["seccion"]))}
            clase, extras = clases[r["rol"]]
            usuarios[r["codigo"]] = clase(*argumentos, *extras)
            usuarios[r["codigo"]].establecer_activo(r["activo"])
        return usuarios


# POO: reconstruye cursos y reutiliza las mismas instancias de usuario en sus relaciones.
class RepositorioAcademico:
    def guardar(self, conexion, cursos):
        sesiones = {}
        for curso in cursos:
            conexion.execute("INSERT INTO cursos VALUES (?,?,?,?,?)", (
                curso.id_curso, curso.nombre, curso.grado,
                curso.docente.codigo_institucional if curso.docente else None, int(curso.activo),
            ))
            conexion.executemany("INSERT INTO matriculas VALUES (?,?)", [
                (curso.id_curso, e.codigo_institucional) for e in curso.estudiantes
            ])
            for unidad in curso.unidades:
                pk_unidad = conexion.execute("INSERT INTO unidades(curso,codigo,titulo,orden) VALUES (?,?,?,?)", (
                    curso.id_curso, unidad.id_unidad, unidad.titulo, unidad.orden,
                )).lastrowid
                for sesion in unidad.sesiones:
                    pk = conexion.execute("INSERT INTO sesiones(unidad,codigo,fecha,tema) VALUES (?,?,?,?)", (
                        pk_unidad, sesion.id_sesion, sesion.fecha.isoformat(), sesion.tema,
                    )).lastrowid
                    sesiones[pk] = sesion
        return sesiones

    def cargar(self, conexion, usuarios):
        cursos = {}
        unidades = {}
        sesiones = {}
        for r in conexion.execute("SELECT * FROM cursos ORDER BY rowid"):
            curso = Curso(r["codigo"], r["nombre"], r["grado"])
            curso.establecer_activo(r["activo"])
            if r["docente"]:
                curso._set_docente(usuarios[r["docente"]])
            cursos[r["codigo"]] = curso
        for r in conexion.execute("SELECT * FROM matriculas ORDER BY rowid"):
            cursos[r["curso"]]._agregar_estudiante(usuarios[r["estudiante"]])
        for r in conexion.execute("SELECT * FROM unidades ORDER BY pk"):
            unidad = UnidadTematica(r["codigo"], r["titulo"], r["orden"])
            cursos[r["curso"]]._unidades.append(unidad)
            unidades[r["pk"]] = unidad
        for r in conexion.execute("SELECT * FROM sesiones ORDER BY pk"):
            sesion = SesionClase(r["codigo"], date.fromisoformat(r["fecha"]), r["tema"])
            unidades[r["unidad"]]._sesiones.append(sesion)
            sesiones[r["pk"]] = sesion
        return cursos, sesiones


# POO: persiste entidades de actividades conservando sus asociaciones.
class RepositorioActividades:
    def guardar(self, conexion, sesiones):
        for pk_sesion, sesion in sesiones.items():
            for a in sesion.asistencias:
                conexion.execute("INSERT INTO asistencias(sesion,codigo,fecha,estado,estudiante) VALUES (?,?,?,?,?)", (
                    pk_sesion, a.id_asistencia, a.fecha.isoformat(), a.estado, a.estudiante.codigo_institucional,
                ))
            for m in sesion.materiales:
                conexion.execute("INSERT INTO materiales(sesion,codigo,titulo,formato,archivo) VALUES (?,?,?,?,?)", (
                    pk_sesion, m.id_material, m.titulo, m.tipo_formato, m.url_archivo,
                ))
            for tarea in sesion.tareas:
                pk_tarea = conexion.execute("INSERT INTO tareas(sesion,codigo,titulo,descripcion,fecha_limite) VALUES (?,?,?,?,?)", (
                    pk_sesion, tarea.id_tarea, tarea.titulo, tarea.descripcion, tarea.fecha_limite.isoformat(),
                )).lastrowid
                for entrega in tarea.entregas:
                    conexion.execute("INSERT INTO entregas(tarea,codigo,estudiante,archivo,fecha,estado,nota,observaciones) VALUES (?,?,?,?,?,?,?,?)", (
                        pk_tarea, entrega.id_entrega, entrega.estudiante.codigo_institucional,
                        entrega.archivo_enviado, entrega.fecha_entrega.isoformat() if entrega.fecha_entrega else None,
                        entrega.estado_entrega, entrega.nota, entrega.observaciones,
                    ))

    def cargar(self, conexion, usuarios, sesiones):
        tareas = {}
        for r in conexion.execute("SELECT * FROM asistencias ORDER BY pk"):
            sesiones[r["sesion"]]._agregar_asistencia(Asistencia(
                r["codigo"], date.fromisoformat(r["fecha"]), r["estado"], usuarios[r["estudiante"]]
            ))
        for r in conexion.execute("SELECT * FROM materiales ORDER BY pk"):
            sesiones[r["sesion"]]._agregar_material(MaterialDidactico(r["codigo"], r["titulo"], r["formato"], r["archivo"]))
        for r in conexion.execute("SELECT * FROM tareas ORDER BY pk"):
            tarea = Tarea(r["codigo"], r["titulo"], r["descripcion"], date.fromisoformat(r["fecha_limite"]))
            sesiones[r["sesion"]]._agregar_tarea(tarea)
            tareas[r["pk"]] = tarea
        for r in conexion.execute("SELECT * FROM entregas ORDER BY pk"):
            entrega = EntregaTarea(r["codigo"], r["archivo"], usuarios[r["estudiante"]], tareas[r["tarea"]])
            entrega._fecha_entrega = date.fromisoformat(r["fecha"]) if r["fecha"] else None
            entrega._estado_entrega = r["estado"]
            entrega._nota = r["nota"]
            entrega._observaciones = r["observaciones"]
            tareas[r["tarea"]]._registrar_entrega(entrega)


# POO: reconstruye subtipos de Pregunta y las relaciones de exámenes y respuestas.
class RepositorioEvaluaciones:
    def guardar(self, conexion, sesiones, revisadas):
        for pk_sesion, sesion in sesiones.items():
            for examen in sesion.examenes:
                pk_examen = conexion.execute("INSERT INTO examenes(sesion,codigo,titulo,duracion) VALUES (?,?,?,?)", (
                    pk_sesion, examen.id_examen, examen.titulo, examen.duracion_minutos,
                )).lastrowid
                preguntas = {}
                for p in examen.preguntas:
                    preguntas[p] = conexion.execute("INSERT INTO preguntas(examen,codigo,tipo,enunciado,puntaje,correcta,opciones,criterio) VALUES (?,?,?,?,?,?,?,?)", (
                        pk_examen, p.id_pregunta, type(p).__name__, p.enunciado, p.puntaje,
                        json.dumps(getattr(p, "_respuesta_correcta", None)),
                        json.dumps(getattr(p, "opciones", []), ensure_ascii=False), getattr(p, "criterio_evaluacion", None),
                    )).lastrowid
                for rendicion in examen.rendiciones:
                    pk = conexion.execute("INSERT INTO rendiciones(examen,codigo,estudiante,inicio,fin,nota,revisada) VALUES (?,?,?,?,?,?,?)", (
                        pk_examen, rendicion.id_rendicion, rendicion.estudiante.codigo_institucional,
                        rendicion.fecha_inicio.isoformat(), rendicion.fecha_fin.isoformat() if rendicion.fecha_fin else None,
                        rendicion.nota_final, int(rendicion in revisadas),
                    )).lastrowid
                    for respuesta in rendicion.respuestas:
                        conexion.execute("INSERT INTO respuestas(rendicion,pregunta,texto,puntaje) VALUES (?,?,?,?)", (
                            pk, preguntas[respuesta.pregunta], respuesta.respuesta_texto, respuesta.puntaje_obtenido,
                        ))

    def cargar(self, conexion, usuarios, sesiones):
        examenes, preguntas, rendiciones = {}, {}, {}
        revisadas = set()
        for r in conexion.execute("SELECT * FROM examenes ORDER BY pk"):
            examen = Examen(r["codigo"], r["titulo"], r["duracion"])
            sesiones[r["sesion"]]._agregar_examen(examen)
            examenes[r["pk"]] = examen
        for r in conexion.execute("SELECT * FROM preguntas ORDER BY pk"):
            argumentos = (r["codigo"], r["enunciado"], r["puntaje"])
            clases = {
                "PreguntaVerdaderoFalso": (PreguntaVerdaderoFalso, (json.loads(r["correcta"]),)),
                "PreguntaRespuestaCorta": (PreguntaRespuestaCorta, (json.loads(r["correcta"]),)),
                "PreguntaOpcionMultiple": (PreguntaOpcionMultiple, (json.loads(r["opciones"]), json.loads(r["correcta"]))),
                "PreguntaAbierta": (PreguntaAbierta, (r["criterio"],)),
            }
            clase, extras = clases[r["tipo"]]
            pregunta = clase(*argumentos, *extras)
            examenes[r["examen"]].agregar_pregunta(pregunta)
            preguntas[r["pk"]] = pregunta
        for r in conexion.execute("SELECT * FROM rendiciones ORDER BY pk"):
            rendicion = RendicionExamen(r["codigo"], usuarios[r["estudiante"]], examenes[r["examen"]])
            rendicion._fecha_inicio = datetime.fromisoformat(r["inicio"])
            rendicion._fecha_fin = datetime.fromisoformat(r["fin"]) if r["fin"] else None
            rendicion._nota_final = r["nota"]
            examenes[r["examen"]]._registrar_rendicion(rendicion)
            rendiciones[r["pk"]] = rendicion
            if r["revisada"]:
                revisadas.add(rendicion)
        for r in conexion.execute("SELECT * FROM respuestas ORDER BY pk"):
            respuesta = RespuestaEstudiante(preguntas[r["pregunta"]], r["texto"])
            respuesta._set_puntaje(r["puntaje"])
            rendiciones[r["rendicion"]]._respuestas.append(respuesta)
        return revisadas


# POO: excepción especializada que conserva el comportamiento base de ValueError.
class ConflictoRevision(ValueError):
    """Otra instancia confirmó cambios desde la lectura del estado actual."""


class RepositorioSistema:
    """Guarda un estado coherente completo dentro de una única transacción local."""

    TABLAS = ("respuestas", "rendiciones", "preguntas", "examenes", "entregas", "tareas",
              "materiales", "asistencias", "sesiones", "unidades", "matriculas", "cursos", "usuarios")

    def __init__(self, ruta=None):
        self.base = BaseDatos(ruta)
        # POO: composición de colaboradores; el repositorio principal delega cada área.
        self.usuarios = RepositorioUsuarios()
        self.academico = RepositorioAcademico()
        self.actividades = RepositorioActividades()
        self.evaluaciones = RepositorioEvaluaciones()

    def guardar(self, sistema):
        try:
            with self.base.conectar() as conexion:
                conexion.execute("BEGIN IMMEDIATE")
                fila = conexion.execute("SELECT revision FROM estado WHERE id=1").fetchone()
                revision = fila[0] if fila else 0
                if revision != sistema._revision:
                    raise ConflictoRevision("Los datos cambiaron en otra ventana. Actualiza o vuelve a abrir la aplicación antes de guardar.")
                for tabla in self.TABLAS:
                    conexion.execute(f"DELETE FROM {tabla}")
                self.usuarios.guardar(conexion, sistema.usuarios)
                sesiones = self.academico.guardar(conexion, sistema.cursos)
                self.actividades.guardar(conexion, sesiones)
                self.evaluaciones.guardar(conexion, sesiones, sistema._revisadas)
                conexion.execute("INSERT OR REPLACE INTO estado VALUES (1,?,?,?,?)", (
                    revision + 1, sistema.curso.id_curso, sistema._administrador.codigo_institucional,
                    sistema._docente.codigo_institucional,
                ))
            sistema._revision = revision + 1
        except sqlite3.Error as exc:
            raise ValueError("No se pudo guardar en la base de datos. Comprueba permisos y espacio e inténtalo de nuevo.") from exc

    def cargar(self):
        from ..servicios.sistema_academico import SistemaAcademico

        with self.base.conectar() as conexion:
            conexion.execute("BEGIN")
            estado = conexion.execute("SELECT * FROM estado WHERE id=1").fetchone()
            if estado is None:
                return None
            usuarios = self.usuarios.cargar(conexion)
            cursos, sesiones = self.academico.cargar(conexion, usuarios)
            self.actividades.cargar(conexion, usuarios, sesiones)
            revisadas = self.evaluaciones.cargar(conexion, usuarios, sesiones)
            sistema = SistemaAcademico(usuarios[estado["administrador"]], usuarios[estado["docente_defecto"]])
            sistema._usuarios = list(usuarios.values())
            sistema._cursos = list(cursos.values())
            sistema._curso = cursos[estado["curso_activo"]]
            sistema._revisadas = revisadas
            sistema._revision = estado["revision"]
            sistema._repositorio = self
            return sistema
