"""Coordinación académica independiente de la interfaz gráfica."""
from __future__ import annotations

from datetime import date, timedelta

from .transacciones import operacion_persistente
from ..modelos.academico import Curso, SesionClase
from ..modelos.actividades import Asistencia, EntregaTarea, Tarea
from ..modelos.evaluaciones import RendicionExamen
from ..modelos.preguntas import (
    PreguntaAbierta,
    PreguntaRespuestaCorta,
    PreguntaVerdaderoFalso,
)
from ..modelos.usuarios import Administrador, Docente, Estudiante, Usuario


# POO: servicio de aplicación; coordina entidades y delega sus reglas académicas.
class SistemaAcademico:
    """Administra el curso activo y coordina operaciones entre sus entidades."""

    def __init__(self, administrador: Administrador, docente: Docente):
        self._repositorio = None
        self._unidad_id = None
        self._sesion_id = None
        self._examen_id = None
        self._revision = 0
        # POO: inyección por constructor; recibe colaboradores ya construidos.
        self._administrador = administrador
        self._docente = docente
        self._usuarios: list[Usuario] = []
        administrador.gestionar_usuarios(self._usuarios, administrador)
        administrador.gestionar_usuarios(self._usuarios, docente)
        self._cursos: list[Curso] = []
        self._curso: Curso | None = None
        self._revisadas: set[RendicionExamen] = set()

    # POO: constructor alternativo; cls permite devolver un sistema inicializado.
    @classmethod
    def abrir_persistente(cls, ruta=None):
        from ..persistencia.repositorios import RepositorioSistema
        from .datos_ejemplo import GeneradorDatosEjemplo

        repositorio = RepositorioSistema(ruta)
        sistema = repositorio.cargar()
        if sistema is None:
            sistema = GeneradorDatosEjemplo().crear()
            try:
                repositorio.guardar(sistema)
            except ValueError:
                existente = repositorio.cargar()
                if existente is None:
                    raise
                return existente
            sistema._repositorio = repositorio
        return sistema

    @property
    def persistente(self) -> bool:
        return self._repositorio is not None

    @property
    def docentes(self) -> list[Docente]:
        return [u for u in self._usuarios if isinstance(u, Docente)]

    @property
    def estudiantes(self) -> list[Estudiante]:
        return [u for u in self._usuarios if isinstance(u, Estudiante)]

    def sesiones(self):
        return [s for c in self._cursos for u in c.unidades for s in u.sesiones]

    @operacion_persistente
    def registrar_docente(self, codigo, nombre, apellido, correo, contrasenia, especialidad):
        if "@" not in correo:
            raise ValueError("Ingresa un correo válido.")
        docente = Docente(codigo, nombre, apellido, correo, contrasenia, especialidad)
        self._administrador.gestionar_usuarios(self._usuarios, docente)
        return docente

    @operacion_persistente
    def matricular_existente(self, estudiante: Estudiante):
        if estudiante not in self.estudiantes:
            raise ValueError("El estudiante debe estar registrado.")
        if estudiante in self.curso.estudiantes:
            raise ValueError("El estudiante ya está matriculado en este curso.")
        if estudiante.grado != self.curso.grado:
            raise ValueError("El grado del estudiante debe coincidir con el del curso.")
        self._administrador.matricular_estudiante(estudiante, self.curso)

    @classmethod
    def con_datos_ejemplo(cls) -> SistemaAcademico:
        """Construye el escenario inicial utilizado por la ventana de demostración."""
        administrador = Administrador(
            "ADM01", "Rosa", "Quispe", "rosa@colegio.edu", "admin123", "TOTAL"
        )
        docente = Docente(
            "DOC01", "Luis", "Huamán", "luis@colegio.edu", "doc123", "Matemática"
        )
        sistema = cls(administrador, docente)
        sistema.crear_curso("MAT3", "Matemática", "3ro", "Álgebra", "Ecuaciones lineales")
        estudiante = sistema.matricular_estudiante(
            "EST01", "Ana", "Flores", "ana@colegio.edu", "est123", "A"
        )
        sistema.registrar_asistencia(estudiante, "PRESENTE")
        tarea = sistema.crear_tarea(
            "Ejercicios de ecuaciones", "Resolver los ejercicios 1 al 10",
            date.today() + timedelta(days=3),
        )
        entrega = sistema.entregar_tarea(tarea, estudiante.codigo_institucional, "ejercicios_ana.pdf")
        sistema.calificar_entrega(entrega, 18, "Muy buen trabajo")
        return sistema

    @property
    def usuarios(self) -> list[Usuario]:
        return list(self._usuarios)

    @property
    def cursos(self) -> list[Curso]:
        return list(self._cursos)

    @property
    def curso(self) -> Curso:
        if self._curso is None:
            raise ValueError("Primero crea un curso.")
        return self._curso

    @property
    def sesion(self) -> SesionClase:
        sesiones = self.unidad.sesiones
        if not sesiones:
            raise ValueError("Crea una sesión en esta unidad.")
        return next((s for s in sesiones if s.id_sesion == self._sesion_id), sesiones[0])

    @property
    def unidad(self):
        return next((u for u in self.curso.unidades if u.id_unidad == self._unidad_id), self.curso.unidades[0])

    @property
    def examen(self):
        if not self.sesion.examenes:
            raise ValueError("Crea una evaluación en esta sesión.")
        return next((e for e in self.sesion.examenes if e.id_examen == self._examen_id), self.sesion.examenes[0])

    @operacion_persistente
    def seleccionar_curso(self, curso: Curso) -> None:
        if curso not in self._cursos:
            raise ValueError("El curso debe estar registrado en el sistema.")
        self._curso = curso

    @operacion_persistente
    def crear_curso(self, codigo: str, nombre: str, grado: str,
                    unidad: str, tema: str, docente: Docente | None = None) -> Curso:
        if any(c.id_curso == codigo for c in self._cursos):
            raise ValueError("Ya existe un curso con ese código.")
        docente = docente if docente is not None else self._docente
        if docente not in self.docentes or not docente.activo:
            raise ValueError("Selecciona un docente registrado.")
        curso = Curso(codigo, nombre, grado)
        self._administrador.asignar_docente(docente, curso)
        sesion = curso.agregar_unidad("U1", unidad).agregar_sesion("S1", date.today(), tema)
        examen = docente.crear_examen(sesion, "E1", "Evaluación de práctica", 30)
        examen.agregar_pregunta(PreguntaVerdaderoFalso(
            "P1", "Python permite utilizar clases y objetos.", 5, True
        ))
        examen.agregar_pregunta(PreguntaRespuestaCorta(
            "P2", "¿Qué palabra se usa para definir una clase en Python?", 5, "class"
        ))
        examen.agregar_pregunta(PreguntaAbierta(
            "P3", "Explica con tus palabras qué es la herencia.", 10, "Claridad y uso de un ejemplo"
        ))
        self._cursos.append(curso)
        self._curso = curso
        return curso

    @operacion_persistente
    def matricular_estudiante(self, codigo: str, nombre: str, apellido: str,
                              correo: str, contrasenia: str, seccion: str) -> Estudiante:
        curso = self.curso
        if "@" not in correo:
            raise ValueError("Ingresa un correo válido.")
        estudiante = Estudiante(codigo, nombre, apellido, correo, contrasenia, curso.grado, seccion)
        self._administrador.gestionar_usuarios(self._usuarios, estudiante)
        self._administrador.matricular_estudiante(estudiante, curso)
        return estudiante

    def buscar_estudiante(self, codigo: str) -> Estudiante:
        for estudiante in self.curso.estudiantes:
            if estudiante.codigo_institucional == codigo:
                if not estudiante.activo:
                    raise ValueError('El estudiante está desactivado.')
                return estudiante
        raise ValueError("El estudiante debe estar matriculado en el curso activo.")

    @operacion_persistente
    def registrar_asistencia(self, estudiante: Estudiante, estado: str) -> Asistencia:
        if estudiante not in self.curso.estudiantes:
            raise ValueError("El estudiante debe estar matriculado en el curso activo.")
        estado = estado.strip().upper()
        if estado not in ("PRESENTE", "AUSENTE", "TARDANZA"):
            raise ValueError("Usa PRESENTE, AUSENTE o TARDANZA.")
        existente = next((a for a in self.sesion.asistencias if a.estudiante is estudiante), None)
        if existente:
            existente._estado = estado
            return existente
        asistencia = self.curso.docente.registrar_asistencia(self.sesion, estudiante, estado)
        asistencia._fecha = self.sesion.fecha
        return asistencia

    @operacion_persistente
    def crear_tarea(self, titulo: str, descripcion: str, fecha_limite: date) -> Tarea:
        return self.curso.docente.crear_tarea(
            self.sesion, f"T{len(self.sesion.tareas) + 1}", titulo, descripcion, fecha_limite
        )

    @operacion_persistente
    def entregar_tarea(self, tarea: Tarea, codigo_estudiante: str, archivo: str) -> EntregaTarea:
        if tarea not in self.sesion.tareas:
            raise ValueError("La tarea debe pertenecer a la sesión activa.")
        return self.buscar_estudiante(codigo_estudiante).entregar_tarea(tarea, archivo)

    @operacion_persistente
    def calificar_entrega(self, entrega: EntregaTarea, nota: float, observaciones: str) -> None:
        if not any(entrega in tarea.entregas for tarea in self.sesion.tareas):
            raise ValueError("La entrega debe pertenecer a la sesión activa.")
        entrega.calificar(nota, observaciones)

    @operacion_persistente
    def responder_examen(self, codigo_estudiante: str, respuestas: list[str]) -> RendicionExamen:
        estudiante = self.buscar_estudiante(codigo_estudiante)
        examen = self.examen
        if len(respuestas) != len(examen.preguntas) or not all(r.strip() for r in respuestas):
            raise ValueError("Responde todas las preguntas del examen.")
        for pregunta, respuesta in zip(examen.preguntas, respuestas):
            if isinstance(pregunta, PreguntaVerdaderoFalso) and respuesta.strip().lower() not in (
                "true", "verdadero", "v", "false", "falso", "f"
            ):
                raise ValueError("En las preguntas de verdadero/falso, elige una opción válida.")
        rendicion = estudiante.rendir_examen(examen)
        for pregunta, respuesta in zip(examen.preguntas, respuestas):
            rendicion.responder(pregunta, respuesta)
        rendicion.calificar_automatico()
        rendicion.calcular_nota_final()
        return rendicion

    @operacion_persistente
    def revisar_respuesta_abierta(self, rendicion: RendicionExamen, puntaje: float) -> None:
        if rendicion not in self.examen.rendiciones:
            raise ValueError("La rendición debe pertenecer al examen activo.")
        pregunta = rendicion.respuestas[-1].pregunta
        rendicion.calificar_manual(pregunta, puntaje)
        rendicion.calcular_nota_final()
        self._revisadas.add(rendicion)

    def esta_revisada(self, rendicion: RendicionExamen) -> bool:
        return rendicion in self._revisadas

    @operacion_persistente
    def actualizar_usuario(self, codigo, nombre, apellido, correo, detalle):
        usuario = next(u for u in self.usuarios if u.codigo_institucional == codigo)
        usuario.actualizar(nombre, apellido, correo, detalle)

    @operacion_persistente
    def activar_registro(self, tipo, codigo, activo):
        objetos = self.usuarios if tipo == "usuario" else self.cursos
        objeto = next((o for o in objetos if getattr(o, "codigo_institucional", getattr(o, "id_curso", None)) == codigo), None)
        if objeto is None:
            raise ValueError("Registro inexistente.")
        if objeto is self._administrador and not activo:
            raise ValueError("El administrador principal debe permanecer activo.")
        objeto.establecer_activo(activo)

    @operacion_persistente
    def actualizar_curso(self, nombre, docente):
        self.curso.actualizar(nombre, docente)

    @operacion_persistente
    def crear_unidad(self, titulo):
        unidad = self.curso.agregar_unidad(f"U{len(self.curso.unidades)+1}", titulo)
        return unidad

    @operacion_persistente
    def crear_sesion(self, tema, fecha):
        return self.unidad.agregar_sesion(f"S{len(self.unidad.sesiones)+1}", fecha, tema)

    @operacion_persistente
    def crear_examen_personalizado(self, titulo, duracion, preguntas):
        from .evaluaciones import FabricaPreguntas
        objetos = [FabricaPreguntas().crear(f"P{i+1}", datos) for i, datos in enumerate(preguntas)]
        if not objetos or duracion <= 0:
            raise ValueError("Agrega preguntas y una duración válida.")
        examen = self.curso.docente.crear_examen(self.sesion, f"E{len(self.sesion.examenes)+1}", titulo, duracion)
        for pregunta in objetos:
            examen.agregar_pregunta(pregunta)
        return examen

    @operacion_persistente
    def revisar_abiertas(self, rendicion, puntajes):
        if rendicion not in self.examen.rendiciones:
            raise ValueError("La rendición no pertenece a la evaluación.")
        abiertas = [r.pregunta for r in rendicion.respuestas if r.pregunta.requiere_revision_manual()]
        if set(puntajes) != {p.id_pregunta for p in abiertas}:
            raise ValueError("Califica todas las respuestas abiertas.")
        if any(not 0 <= puntajes[p.id_pregunta] <= p.puntaje for p in abiertas):
            raise ValueError("Puntaje fuera de rango.")
        for pregunta in abiertas:
            rendicion.calificar_manual(pregunta, puntajes[pregunta.id_pregunta])
        rendicion.calcular_nota_final()
        self._revisadas.add(rendicion)
