"""Pruebas de la base relacional, datos iniciales y consistencia del estado."""
from contextlib import closing
from datetime import date
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import sqlite3
import unittest
from unittest.mock import patch

from gestion_academica.servicios.sistema_academico import SistemaAcademico


class PersistenciaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.carpeta = TemporaryDirectory()
        cls.plantilla = Path(cls.carpeta.name) / "plantilla.db"
        SistemaAcademico.abrir_persistente(cls.plantilla)

    @classmethod
    def tearDownClass(cls):
        cls.carpeta.cleanup()

    def setUp(self):
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.ruta = Path(self.temporal.name) / "prueba.db"
        copyfile(self.plantilla, self.ruta)
        self.sistema = SistemaAcademico.abrir_persistente(self.ruta)

    def recargar(self):
        return SistemaAcademico.abrir_persistente(self.ruta)

    def test_carga_inicial_unica_y_distribucion(self):
        for sistema in (self.sistema, self.recargar()):
            self.assertEqual(len(sistema.estudiantes), 100)
            self.assertEqual(len(sistema.docentes), 10)
            self.assertEqual(len(sistema.cursos), 10)
            self.assertEqual([len(c.estudiantes) for c in sistema.cursos], [40] * 10)
            self.assertEqual([len(e.ver_cursos()) for e in sistema.estudiantes], [4] * 100)
            self.assertEqual(len(sistema.sesiones()), 20)
        with closing(sqlite3.connect(self.ruta)) as conexion:
            self.assertEqual(conexion.execute("PRAGMA foreign_key_check").fetchall(), [])
            self.assertEqual(conexion.execute("SELECT count(*) FROM matriculas").fetchone()[0], 400)

    def test_identidad_relaciones_y_credenciales(self):
        sistema = self.sistema
        self.assertIs(sistema.curso.estudiantes[0], sistema.estudiantes[0])
        self.assertIs(sistema.curso.docente.cursos[0], sistema.curso)
        examen = sistema.sesion.examenes[0]
        self.assertIs(examen.rendiciones[0].respuestas[0].pregunta, examen.preguntas[0])
        self.assertTrue(sistema.esta_revisada(examen.rendiciones[0]))
        self.assertTrue(sistema.estudiantes[0].autenticar("EST001", "AulaDemo2026"))
        self.assertFalse(sistema.estudiantes[0].autenticar("EST001", "incorrecta"))
        with closing(sqlite3.connect(self.ruta)) as conexion:
            hashes = [r[0] for r in conexion.execute("SELECT credencial FROM usuarios")]
        self.assertTrue(all(h.startswith("pbkdf2_sha256$") for h in hashes))
        self.assertEqual(len(set(hashes)), len(hashes))

    def test_guardar_matricula_asistencia_y_curso_docente(self):
        sistema = self.sistema
        docente = sistema.registrar_docente("DOC011", "Carmen", "Paz", "carmen@example.com", "clave", "Música")
        curso = sistema.crear_curso("MUS001", "Música", "3ro", "Ritmo", "Notas", docente)
        estudiante = sistema.estudiantes[0]
        sistema.matricular_existente(estudiante)
        sistema.registrar_asistencia(estudiante, "PRESENTE")
        with self.assertRaises(ValueError):
            sistema.matricular_existente(estudiante)
        otro = self.recargar()
        self.assertEqual(otro.curso.id_curso, curso.id_curso)
        self.assertEqual(otro.curso.docente.codigo_institucional, "DOC011")
        self.assertEqual(len(otro.curso.estudiantes), 1)
        self.assertEqual(otro.sesion.asistencias[0].estado, "PRESENTE")
        self.assertIn(otro.curso, otro.estudiantes[0].ver_cursos())

    def test_recupera_actividad_entrega_y_revision(self):
        sistema = self.sistema
        tarea = sistema.crear_tarea("Prueba", "Actividad persistente", date.today())
        entrega = sistema.entregar_tarea(tarea, "EST001", "trabajo.pdf")
        sistema.calificar_entrega(entrega, 19, "Revisado")
        rendicion = sistema.responder_examen("EST001", ["verdadero", "5", "5", "Ejemplo"])
        sistema.revisar_respuesta_abierta(rendicion, 4)
        otro = self.recargar()
        recuperada = otro.sesion.tareas[-1].entregas[0]
        self.assertEqual(recuperada.nota, 19)
        self.assertEqual(recuperada.observaciones, "Revisado")
        self.assertEqual(recuperada.fecha_entrega, entrega.fecha_entrega)
        intento = otro.sesion.examenes[0].rendiciones[-1]
        self.assertEqual(intento.nota_final, 19)
        self.assertTrue(otro.esta_revisada(intento))

    def test_fallo_de_guardado_restaura_objetos_y_base(self):
        sistema = self.sistema
        curso = sistema.curso
        entrega = sistema.sesion.tareas[0].entregas[0]
        nota = entrega.nota
        with patch.object(sistema._repositorio.evaluaciones, "guardar", side_effect=sqlite3.OperationalError("fallo")):
            with self.assertRaises(ValueError):
                sistema.calificar_entrega(entrega, 20, "Cambio fallido")
        self.assertIs(sistema.curso, curso)
        self.assertIs(sistema.sesion.tareas[0].entregas[0], entrega)
        self.assertEqual(entrega.nota, nota)
        self.assertEqual(self.recargar().sesion.tareas[0].entregas[0].nota, nota)
        sistema.calificar_entrega(entrega, 20, "Reintento")
        self.assertEqual(self.recargar().sesion.tareas[0].entregas[0].nota, 20)

    def test_otra_ventana_no_sobrescribe_cambios(self):
        otra = self.recargar()
        self.sistema.crear_tarea("Nueva", "Primera ventana", date.today())
        with self.assertRaises(ValueError):
            otra.crear_tarea("Conflicto", "Segunda ventana", date.today())
        self.assertEqual(len(otra.sesion.tareas), 2)
        self.assertEqual(len(self.recargar().sesion.tareas), 3)

    def test_restriccion_matricula_y_seleccion_al_reabrir(self):
        curso = self.sistema.cursos[4]
        self.sistema.seleccionar_curso(curso)
        self.assertEqual(self.recargar().curso.id_curso, curso.id_curso)
        with closing(sqlite3.connect(self.ruta)) as conexion:
            matricula = conexion.execute("SELECT curso,estudiante FROM matriculas LIMIT 1").fetchone()
            with self.assertRaises(sqlite3.IntegrityError):
                conexion.execute("INSERT INTO matriculas VALUES (?,?)", matricula)
