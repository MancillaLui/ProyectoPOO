"""Pantallas académicas construidas mediante composición de componentes."""
from datetime import date, timedelta
from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from ..modelos.preguntas import PreguntaVerdaderoFalso, PreguntaOpcionMultiple

from .componentes import CampoFormulario as Campo
from .componentes import Formulario, PanelDesplazable, TablaDatos


# POO: clase base de vistas; reutiliza el contenedor y el acceso al servicio compartido.
class VistaAcademica(ttk.Frame):
    """Comparte contexto y presentación de las pantallas del curso activo."""

    def __init__(self, parent, app):
        super().__init__(parent)
        self.app = app
        self.sistema = app.sistema
        self.panel = PanelDesplazable(self)
        self.panel.pack(fill="both", expand=True)
        self.cuerpo = self.panel.contenido

    @property
    def sesion(self):
        return self.sistema.sesion

    def formulario(self, titulo, campos, guardar, texto_guardar="Guardar"):
        return Formulario(self.app, titulo, campos, guardar, self.app.actualizar, texto_guardar)

    def seleccionar(self, tabla, mensaje):
        objeto = tabla.seleccionado()
        if objeto is None:
            messagebox.showinfo("Selecciona un registro", mensaje, parent=self.app)
        return objeto

    def campo_estudiante(self):
        opciones = tuple(f"{e.codigo_institucional} · {e.nombre} {e.apellido}" for e in self.sistema.curso.estudiantes)
        return Campo("Estudiante", opciones[0], opciones=opciones)

    def codigo_estudiante(self, seleccion):
        codigos = {f"{e.codigo_institucional} · {e.nombre} {e.apellido}": e.codigo_institucional
                   for e in self.sistema.curso.estudiantes}
        return codigos[seleccion]

    def finalizar(self):
        self.panel.enlazar_rueda()


class VistaEstudiantes(VistaAcademica):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self._construir()

    def _construir(self):
        barra = ttk.Frame(self.cuerpo)
        barra.pack(fill="x", pady=(0, 14))
        ttk.Label(barra, text=f"{len(self.sistema.curso.estudiantes)} estudiantes matriculados", style="Muted.TLabel").pack(side="left")
        boton = ttk.Button(barra, text="Registrar asistencia", command=self.registrar_asistencia)
        boton.pack(side="right")
        if not self.sistema.curso.estudiantes:
            boton.state(["disabled"])
        estudiantes = self.sistema.curso.estudiantes
        estados = {a.estudiante.codigo_institucional: a.estado for a in self.sesion.asistencias}
        self.tabla = TablaDatos(self.cuerpo, [("CÓDIGO", 100), ("ESTUDIANTE", 240), ("GRADO", 80), ("SECCIÓN", 80), ("ASISTENCIA", 140)],
                               [(e.codigo_institucional, f"{e.nombre} {e.apellido}", e.grado, e.seccion, estados.get(e.codigo_institucional, "Sin registro")) for e in estudiantes],
                               estudiantes, "Este curso todavía no tiene estudiantes", self.matricular, "Matricular estudiante",
                               estados=[estados.get(e.codigo_institucional, "Sin registro") for e in estudiantes], altura=8)
        self.tabla.pack(fill="x")
        self.finalizar()

    def matricular(self):
        def guardar(v):
            self.sistema.matricular_estudiante(v["Código"], v["Nombre"], v["Apellido"], v["Correo"], v["Contraseña"], v["Sección"])
        self.formulario("Matricular estudiante", [Campo("Código"), Campo("Nombre"), Campo("Apellido"),
                         Campo("Correo", tipo="correo"), Campo("Contraseña", tipo="clave"), Campo("Sección", "A")], guardar, "Matricular")

    def registrar_asistencia(self):
        estudiante = self.seleccionar(self.tabla, "Selecciona un estudiante para registrar su asistencia.")
        if estudiante is None:
            return
        def guardar(v):
            self.sistema.registrar_asistencia(estudiante, v["Asistencia"])
        self.formulario(f"Asistencia de {estudiante.nombre}", [Campo("Asistencia", "PRESENTE", opciones=("PRESENTE", "AUSENTE", "TARDANZA"))], guardar)


# POO: herencia y especialización de la vista común para trabajar con tareas.
class VistaTareas(VistaAcademica):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        barra = ttk.Frame(self.cuerpo)
        barra.pack(fill="x", pady=(0, 12))
        ttk.Label(barra, text="Tareas de la sesión", style="Section.TLabel").pack(side="left")
        boton = ttk.Button(barra, text="Entregar archivo", command=self.entregar)
        boton.pack(side="right")
        if not self.sesion.tareas or not self.sistema.curso.estudiantes:
            boton.state(["disabled"])
        tareas = self.sesion.tareas
        self.tabla_tareas = TablaDatos(self.cuerpo, [("TAREA", 220), ("DESCRIPCIÓN", 260), ("FECHA LÍMITE", 130), ("ENTREGAS", 80)],
                                      [(t.titulo, t.descripcion, t.fecha_limite.strftime("%d/%m/%Y"), len(t.entregas)) for t in tareas],
                                      tareas, "Crea la primera tarea de esta sesión", self.nueva_tarea, "Nueva tarea", altura=3)
        self.tabla_tareas.pack(fill="x")
        barra_entregas = ttk.Frame(self.cuerpo)
        barra_entregas.pack(fill="x", pady=(24, 12))
        ttk.Label(barra_entregas, text="Entregas y calificaciones", style="Section.TLabel").pack(side="left")
        entregas = [e for t in tareas for e in t.entregas]
        calificar = ttk.Button(barra_entregas, text="Calificar entrega", command=self.calificar_entrega)
        calificar.pack(side="right")
        if not entregas:
            calificar.state(["disabled"])
        self.tabla_entregas = TablaDatos(self.cuerpo, [("ESTUDIANTE", 210), ("ARCHIVO", 220), ("ESTADO", 140), ("NOTA / 20", 100)],
                                        [(str(e.estudiante), Path(e.archivo_enviado).name, e.estado_entrega, f"{e.nota:g}" if e.estado_entrega == "CALIFICADA" else "Pendiente") for e in entregas],
                                        entregas, "Las entregas aparecerán aquí", self.entregar if tareas and self.sistema.curso.estudiantes else None,
                                        "Entregar una tarea", estados=[e.estado_entrega for e in entregas], altura=3)
        self.tabla_entregas.pack(fill="x")
        self.finalizar()

    def nueva_tarea(self):
        def guardar(v):
            self.sistema.crear_tarea(v["Título"], v["Descripción"], date.fromisoformat(v["Fecha límite (AAAA-MM-DD)"]))
        self.formulario("Nueva tarea", [Campo("Título"), Campo("Descripción", tipo="multilinea"),
                         Campo("Fecha límite (AAAA-MM-DD)", (date.today() + timedelta(days=3)).isoformat(), "fecha")], guardar, "Crear tarea")

    def entregar(self):
        tarea = self.seleccionar(self.tabla_tareas, "Selecciona una tarea para entregar.")
        if tarea is None:
            return
        if not self.sistema.curso.estudiantes:
            messagebox.showinfo("Matrícula requerida", "Primero matricula un estudiante en este curso.", parent=self.app)
            return
        archivo = filedialog.askopenfilename(title="Selecciona el archivo de la tarea", parent=self.app)
        if not archivo:
            return
        def guardar(v):
            self.sistema.entregar_tarea(tarea, self.codigo_estudiante(v["Estudiante"]), archivo)
        self.formulario("Entregar tarea", [self.campo_estudiante()], guardar, "Registrar entrega")

    def calificar_entrega(self):
        entrega = self.seleccionar(self.tabla_entregas, "Selecciona una entrega para calificar.")
        if entrega is None:
            return
        def guardar(v):
            self.sistema.calificar_entrega(entrega, float(v["Nota (0 a 20)"]), v["Observaciones"])
        self.formulario("Calificar entrega", [Campo("Nota (0 a 20)", str(entrega.nota), "numero"),
                         Campo("Observaciones", entrega.observaciones, "multilinea", obligatorio=False)], guardar, "Guardar calificación")


class VistaEvaluaciones(VistaAcademica):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        examen = self.sesion.examenes[0]
        ficha = ttk.Frame(self.cuerpo, style="Card.TFrame", padding=22)
        ficha.pack(fill="x", pady=(0, 24))
        maximo = sum(p.puntaje for p in examen.preguntas)
        ttk.Label(ficha, text=examen.titulo, style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(ficha, text=f"{len(examen.preguntas)} preguntas · {examen.duracion_minutos} minutos · {maximo:g} puntos", style="CardMuted.TLabel").pack(anchor="w", pady=(8, 12))
        ttk.Label(ficha, text="Las respuestas abiertas requieren revisión del docente.", style="Card.TLabel", wraplength=500).pack(anchor="w")
        barra = ttk.Frame(self.cuerpo)
        barra.pack(fill="x", pady=(0, 12))
        ttk.Label(barra, text="Resultados del examen", style="Section.TLabel").pack(side="left")
        revisar = ttk.Button(barra, text="Revisar respuesta abierta", command=self.revisar_examen)
        revisar.pack(side="right")
        if not examen.rendiciones:
            revisar.state(["disabled"])
        estados = ["Revisado" if self.sistema.esta_revisada(r) else "Pendiente de revisión" for r in examen.rendiciones]
        self.tabla = TablaDatos(self.cuerpo, [("ESTUDIANTE", 260), (f"PUNTAJE / {maximo:g}", 130), ("REVISIÓN", 240)],
                               [(str(r.estudiante), f"{r.nota_final:g} / {maximo:g}", estado) for r, estado in zip(examen.rendiciones, estados)],
                               examen.rendiciones, "Todavía no hay exámenes respondidos",
                               self.responder_examen if self.sistema.curso.estudiantes else lambda: app.mostrar("Estudiantes"),
                               "Responder examen" if self.sistema.curso.estudiantes else "Matricular estudiante", estados=estados, altura=5)
        self.tabla.pack(fill="x")
        self.finalizar()

    def responder_examen(self):
        if not self.sistema.curso.estudiantes:
            messagebox.showinfo("Matrícula requerida", "Primero matricula un estudiante en este curso.", parent=self.app)
            return
        examen = self.sesion.examenes[0]
        campos = [self.campo_estudiante()]
        for i, pregunta in enumerate(examen.preguntas):
            campo = Campo(pregunta.enunciado)
            if isinstance(pregunta, PreguntaVerdaderoFalso):
                campo.opciones = ("Verdadero", "Falso")
            if isinstance(pregunta, PreguntaOpcionMultiple):
                campo.opciones = tuple(pregunta.opciones)
            if pregunta.requiere_revision_manual():
                campo.tipo = "multilinea"
            campos.append(campo)
        def guardar(v):
            self.sistema.responder_examen(self.codigo_estudiante(v["Estudiante"]), [v[p.enunciado] for p in examen.preguntas])
        self.formulario("Responder examen", campos, guardar, "Enviar respuestas")

    def revisar_examen(self):
        rendicion = self.seleccionar(self.tabla, "Selecciona un examen respondido para revisarlo.")
        if rendicion is None:
            return
        respuesta = rendicion.respuestas[-1]
        pregunta = respuesta.pregunta
        def guardar(v):
            self.sistema.revisar_respuesta_abierta(rendicion, float(v["Puntaje"]))
        dialogo = self.formulario("Revisar respuesta abierta", [
            Campo("Respuesta del estudiante", respuesta.respuesta_texto, "multilinea"),
            Campo("Puntaje", str(respuesta.puntaje_obtenido), "numero", maximo=pregunta.puntaje),
        ], guardar, "Guardar revisión")
        dialogo.controles["Respuesta del estudiante"].configure(state="disabled")
        ttk.Label(dialogo, text=f"Criterio · {pregunta.criterio_evaluacion}", style="Muted.TLabel", wraplength=470, padding=(24, 8)).pack(before=dialogo.error_general, fill="x")
