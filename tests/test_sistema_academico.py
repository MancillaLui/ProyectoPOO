"""Regresiones de la separación entre la interfaz y los casos de uso."""
import unittest
from datetime import date

from gestion_academica.servicios.sistema_academico import SistemaAcademico


class SistemaAcademicoTests(unittest.TestCase):
    def setUp(self):
        self.sistema = SistemaAcademico.con_datos_ejemplo()

    def test_datos_iniciales_y_copias_de_colecciones(self):
        self.assertEqual(self.sistema.curso.nombre, "Matemática")
        self.assertEqual(self.sistema.sesion.tareas[0].entregas[0].nota, 18)
        self.sistema.cursos.clear()
        self.sistema.usuarios.clear()
        self.assertEqual(len(self.sistema.cursos), 1)
        self.assertEqual(len(self.sistema.usuarios), 3)

    def test_matricula_asistencia_y_rechazo_de_duplicados(self):
        estudiante = self.sistema.matricular_estudiante(
            "EST02", "Lucía", "Pérez", "lucia@example.com", "clave", "B"
        )
        self.assertIn(self.sistema.curso, estudiante.ver_cursos())
        self.assertIn(estudiante, self.sistema.curso.estudiantes)
        asistencia = self.sistema.registrar_asistencia(estudiante, "tardanza")
        self.assertEqual(asistencia.estado, "TARDANZA")
        with self.assertRaises(ValueError):
            self.sistema.matricular_estudiante(
                "EST02", "Otra", "Persona", "otra@example.com", "clave", "A"
            )
        self.assertEqual(len(self.sistema.curso.estudiantes), 2)

    def test_entrega_y_calificacion_fuera_de_rango(self):
        tarea = self.sistema.crear_tarea("Ensayo", "Explicar POO", date.today())
        entrega = self.sistema.entregar_tarea(tarea, "EST01", "ensayo.pdf")
        with self.assertRaises(ValueError):
            self.sistema.calificar_entrega(entrega, 21, "Inválida")
        self.assertEqual(entrega.estado_entrega, "ENTREGADA")
        self.sistema.calificar_entrega(entrega, 19, "Bien")
        self.assertEqual(entrega.nota, 19)
        self.assertEqual(entrega.estado_entrega, "CALIFICADA")

    def test_operaciones_entre_cursos_se_rechazan(self):
        curso_original = self.sistema.curso
        estudiante = curso_original.estudiantes[0]
        tarea = self.sistema.sesion.tareas[0]
        entrega = tarea.entregas[0]
        self.sistema.crear_curso("POO1", "Programación", "4to", "Objetos", "Clases")
        with self.assertRaises(ValueError):
            self.sistema.registrar_asistencia(estudiante, "PRESENTE")
        with self.assertRaises(ValueError):
            self.sistema.entregar_tarea(tarea, "EST01", "archivo.pdf")
        with self.assertRaises(ValueError):
            self.sistema.calificar_entrega(entrega, 20, "Otra sesión")
        self.assertEqual(entrega.nota, 18)
        self.sistema.seleccionar_curso(curso_original)
        self.assertIs(self.sistema.curso, curso_original)
        with self.assertRaises(ValueError):
            self.sistema.crear_curso("MAT3", "Duplicado", "3ro", "Unidad", "Tema")
        self.assertIs(self.sistema.curso, curso_original)

    def test_respuestas_invalidas_conservan_las_rendiciones(self):
        examen = self.sistema.sesion.examenes[0]
        for respuestas in (["verdadero"], ["inválido", "class", "Texto"], ["v", "class", " "]):
            with self.subTest(respuestas=respuestas), self.assertRaises(ValueError):
                self.sistema.responder_examen("EST01", respuestas)
        self.assertEqual(examen.rendiciones, [])

    def test_revision_y_notas_se_conservan_al_cambiar_de_curso(self):
        curso_original = self.sistema.curso
        rendicion = self.sistema.responder_examen("EST01", ["v", "class", "Explicación"])
        self.assertEqual(rendicion.nota_final, 10)
        with self.assertRaises(ValueError):
            self.sistema.revisar_respuesta_abierta(rendicion, 11)
        self.assertFalse(self.sistema.esta_revisada(rendicion))
        self.sistema.revisar_respuesta_abierta(rendicion, 8)
        self.assertEqual(rendicion.nota_final, 18)
        self.sistema.crear_curso("POO1", "Programación", "4to", "Objetos", "Clases")
        with self.assertRaises(ValueError):
            self.sistema.revisar_respuesta_abierta(rendicion, 5)
        self.sistema.matricular_estudiante("EST02", "Luis", "Prueba", "luis@example.com", "clave", "A")
        otra = self.sistema.responder_examen("EST02", ["v", "class", "Texto"])
        self.assertEqual(rendicion.id_rendicion, otra.id_rendicion)
        self.assertFalse(self.sistema.esta_revisada(otra))
        self.sistema.seleccionar_curso(curso_original)
        self.assertTrue(self.sistema.esta_revisada(rendicion))
        self.assertEqual(rendicion.nota_final, 18)


if __name__ == "__main__":
    unittest.main()
