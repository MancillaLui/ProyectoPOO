"""Escenario ficticio determinista para la primera apertura de la base de datos."""
from datetime import date, timedelta

from ..modelos.preguntas import (
    PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaOpcionMultiple, PreguntaAbierta,
)
from ..modelos.usuarios import Administrador, Docente, Estudiante


# POO: construye instancias y enlaza sus asociaciones en un escenario reproducible.
class GeneradorDatosEjemplo:
    ASIGNATURAS = (
        ("Matemática", "Álgebra", "Ecuaciones lineales", "El resultado de 2 + 3 es 5.", "5", ["4", "5", "6"], "5"),
        ("Comunicación", "Lenguaje", "Tipos de texto", "El sustantivo puede nombrar personas.", "sustantivo", ["Sustantivo", "Verbo", "Adverbio"], "Sustantivo"),
        ("Inglés", "Vocabulary", "Everyday words", "House significa casa.", "house", ["House", "Car", "Tree"], "House"),
        ("Biología", "La vida", "La célula", "La célula es una unidad básica de la vida.", "célula", ["Célula", "Roca", "Metal"], "Célula"),
        ("Física", "Movimiento", "Velocidad", "La velocidad relaciona desplazamiento y tiempo.", "velocidad", ["m/s", "kg", "litro"], "m/s"),
        ("Química", "Materia", "Elementos químicos", "El símbolo del oxígeno es O.", "O", ["O", "Au", "Fe"], "O"),
        ("Historia", "Civilizaciones", "El mundo inca", "Cusco fue la capital del Tahuantinsuyo.", "Cusco", ["Cusco", "Lima", "Trujillo"], "Cusco"),
        ("Geografía", "Nuestro planeta", "Continentes", "Perú se encuentra en América del Sur.", "América", ["América", "Europa", "Oceanía"], "América"),
        ("Arte", "Expresión visual", "El color", "Rojo es un color primario en el modelo tradicional de pintura.", "rojo", ["Rojo", "Verde", "Violeta"], "Rojo"),
        ("Tecnología", "Programación", "Clases y objetos", "Python permite crear clases.", "class", ["class", "print", "input"], "class"),
    )
    PREGUNTAS_CORTAS = (
        "¿Cuánto es 2 + 3?", "¿Qué clase de palabra nombra personas o cosas?",
        "¿Cómo se escribe casa en inglés?", "¿Cuál es la unidad básica de la vida?",
        "¿Qué magnitud relaciona desplazamiento y tiempo?", "¿Cuál es el símbolo del oxígeno?",
        "¿Cuál fue la capital del Tahuantinsuyo?", "¿En qué continente se encuentra Perú?",
        "Escribe un color primario del modelo tradicional de pintura.", "¿Qué palabra define una clase en Python?",
    )
    NOMBRES = ("Ana", "Luis", "Lucía", "Diego", "Valeria", "Mateo", "Camila", "Sebastián", "Mariana", "Gabriel",
               "Sofía", "Andrés", "Daniela", "Nicolás", "Paula", "Joaquín", "Renata", "Adrián", "Elena", "Martín")
    APELLIDOS = ("Flores", "Quispe", "García", "Rojas", "Torres", "Mendoza", "Vargas", "Pérez", "Castro", "Salazar")

    def crear(self):
        from .sistema_academico import SistemaAcademico

        admin = Administrador("ADM001", "Rosa", "Quispe", "admin@example.com", "AulaDemo2026", "TOTAL")
        primero = Docente("DOC001", "Luis", "Huamán", "docente001@example.com", "AulaDemo2026", "Matemática")
        sistema = SistemaAcademico(admin, primero)
        for i, asignatura in enumerate(self.ASIGNATURAS):
            nombre, unidad, tema, afirmacion, corta, opciones, correcta = asignatura
            docente = primero if i == 0 else sistema.registrar_docente(
                f"DOC{i + 1:03}", self.NOMBRES[i + 4], self.APELLIDOS[i],
                f"docente{i + 1:03}@example.com", "AulaDemo2026", nombre,
            )
            curso = sistema.crear_curso(f"CUR{i + 1:03}", nombre, "3ro", unidad, tema, docente)
            sesion = sistema.sesion
            curso.unidades[0].agregar_sesion("S2", date.today() + timedelta(days=7), f"Aplicaciones de {tema.lower()}")
            # Sustituye la práctica inicial de POO por preguntas de la asignatura.
            examen = sesion.examenes[0]
            examen._titulo = f"Práctica de {nombre}"
            examen._preguntas = [
                PreguntaVerdaderoFalso("P1", afirmacion, 5, True),
                PreguntaRespuestaCorta("P2", self.PREGUNTAS_CORTAS[i], 5, corta),
                PreguntaOpcionMultiple("P3", f"Selecciona la opción relacionada con {tema.lower()}.", 5, opciones, correcta),
                PreguntaAbierta("P4", f"Explica un ejemplo sobre {tema.lower()}.", 5, "Claridad, precisión y ejemplo propio"),
            ]
            docente.publicar_material(sesion, "M1", f"Guía de {nombre}", "Referencia", f"materiales/{curso.id_curso}/guia.pdf")
            sistema.crear_tarea(f"Actividad de {nombre}", f"Desarrollar los ejercicios de {tema.lower()}.", date.today() + timedelta(days=i % 5 + 1))
            sistema.crear_tarea(f"Proyecto de {nombre}", f"Preparar un ejemplo aplicado de {unidad.lower()}.", date.today() + timedelta(days=8 + i % 4))
        for i in range(100):
            estudiante = Estudiante(
                f"EST{i + 1:03}", self.NOMBRES[i % 20],
                f"{self.APELLIDOS[i // 10]} {self.APELLIDOS[i % 10]}",
                f"estudiante{i + 1:03}@example.com", "AulaDemo2026", "3ro", "ABCDE"[i // 20],
            )
            admin.gestionar_usuarios(sistema._usuarios, estudiante)
            for desplazamiento in range(4):
                curso = sistema.cursos[(i + desplazamiento) % 10]
                admin.matricular_estudiante(estudiante, curso)
        for i, curso in enumerate(sistema.cursos):
            sistema.seleccionar_curso(curso)
            for j, estudiante in enumerate(curso.estudiantes):
                sistema.registrar_asistencia(estudiante, ("PRESENTE", "PRESENTE", "PRESENTE", "TARDANZA", "AUSENTE")[j % 5])
                if j < 12:
                    entrega = sistema.entregar_tarea(sistema.sesion.tareas[0], estudiante.codigo_institucional,
                                                     f"ejemplos/{curso.id_curso}/{estudiante.codigo_institucional}.pdf")
                    if j < 8:
                        sistema.calificar_entrega(entrega, 13 + j % 8, "Entrega ficticia para demostración.")
                if j < 5:
                    asignatura = self.ASIGNATURAS[i]
                    rendicion = sistema.responder_examen(estudiante.codigo_institucional, [
                        "verdadero", asignatura[4], asignatura[6], f"Ejemplo de {asignatura[2].lower()} explicado por el estudiante.",
                    ])
                    if j < 3:
                        sistema.revisar_respuesta_abierta(rendicion, 3 + j)
        sistema.seleccionar_curso(sistema.cursos[0])
        return sistema
