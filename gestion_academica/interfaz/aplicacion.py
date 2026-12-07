"""Ventana principal y navegación del panel académico."""
from __future__ import annotations

from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

from ..servicios.sistema_academico import SistemaAcademico
from .componentes import CampoFormulario, Formulario
from .tema import TemaVisual
from .vistas import VistaEvaluaciones, VistaTareas
from .directorios import VistaInicio, VistaCursos, VistaDocentes, VistaDirectorioEstudiantes


# POO: herencia de la ventana Tk; coordina vistas y un servicio académico.
class Aplicacion(tk.Tk):
    """Compone las vistas y comparte su servicio de gestión académica."""

    VISTAS = {"Inicio": VistaInicio, "Cursos": VistaCursos, "Estudiantes": VistaDirectorioEstudiantes,
              "Docentes": VistaDocentes, "Tareas": VistaTareas, "Evaluaciones": VistaEvaluaciones}

    def __init__(self, sistema: SistemaAcademico | None = None):
        super().__init__()
        self.withdraw()
        self.title("Aula · Gestión académica")
        self.geometry("1240x820")
        self.minsize(980, 650)
        try:
            self.sistema = sistema if sistema is not None else SistemaAcademico.abrir_persistente()
        except (OSError, sqlite3.Error, ValueError) as exc:
            messagebox.showerror("No se pudo abrir Aula", str(exc), parent=self)
            self.destroy()
            raise
        self.tema = TemaVisual(self)
        self.vista = "Inicio"
        self._estructura()
        self.mostrar(self.vista)
        self.deiconify()

    def _estructura(self):
        t = self.tema
        lateral = tk.Frame(self, background=t.NAVEGACION, width=190)
        lateral.pack(side="left", fill="y")
        lateral.pack_propagate(False)
        tk.Label(lateral, text="aula", font=(t.fuente, 34, "bold"), background=t.NAVEGACION, foreground="white").pack(anchor="w", padx=24, pady=(28, 0))
        tk.Label(lateral, text="Gestión académica", background=t.NAVEGACION, foreground="#9eb0ce").pack(anchor="w", padx=26, pady=(0, 40))
        self.botones = {}
        for nombre in self.VISTAS:
            boton = tk.Button(lateral, text=nombre, anchor="w", font=(t.fuente, 10),
                              background=t.NAVEGACION, foreground="#c7d3e8", activebackground="#243e66",
                              activeforeground="white", relief="flat", bd=0, padx=18, pady=14,
                              cursor="hand2", command=lambda vista=nombre: self.mostrar(vista))
            boton.pack(fill="x", padx=12, pady=4)
            self.botones[nombre] = boton
        tk.Label(lateral, text="SQLite · Guardado automático" if self.sistema.persistente else "Demostración en memoria", justify="left", background=t.NAVEGACION,
                 foreground="#a4b6d2", wraplength=145, font=(t.fuente, 9)).pack(side="bottom", anchor="w", padx=24, pady=24)
        principal = ttk.Frame(self, padding=(26, 22))
        principal.pack(fill="both", expand=True)
        contexto = ttk.Frame(principal)
        contexto.pack(fill="x", pady=(0, 24))
        ttk.Label(contexto, text="Curso activo", style="Muted.TLabel").pack(side="left", padx=(0, 12))
        self.selector = ttk.Combobox(contexto, state="readonly", width=28)
        self.selector.pack(side="left")
        self.selector.bind("<<ComboboxSelected>>", self._cambiar_curso)
        encabezado = ttk.Frame(principal)
        encabezado.pack(fill="x", pady=(0, 5))
        self.titulo = ttk.Label(encabezado, style="Title.TLabel")
        self.titulo.pack(side="left")
        self.accion = ttk.Button(encabezado, style="Primary.TButton")
        self.accion.pack(side="right")
        self.subtitulo = ttk.Label(principal, style="Muted.TLabel")
        self.subtitulo.pack(anchor="w", pady=(0, 22))
        self.contenido = ttk.Frame(principal)
        self.contenido.pack(fill="both", expand=True)
        pie = ttk.Frame(principal)
        pie.pack(fill="x", pady=(14, 0))
        self.estado = ttk.Label(pie, text="Datos locales · Guardado automático" if self.sistema.persistente else "Demostración en memoria", style="Muted.TLabel")
        self.estado.pack(side="left")
        ttk.Label(pie, text=date.today().strftime("%d/%m/%Y"), style="Muted.TLabel").pack(side="right")

    def _cambiar_curso(self, _event):
        curso = self.sistema.cursos[self.selector.current()]
        if self.activar_curso(curso):
            self.actualizar()

    def activar_curso(self, curso):
        try:
            self.sistema.seleccionar_curso(curso)
        except ValueError as exc:
            self.selector.current(self.sistema.cursos.index(self.sistema.curso))
            messagebox.showerror("No se pudo cambiar de curso", str(exc), parent=self)
            return False
        return True

    def actualizar(self):
        self.mostrar(self.vista)
        self.estado.configure(text="Cambios guardados en SQLite" if self.sistema.persistente else "Datos actualizados en memoria")

    def mostrar(self, nombre):
        self.vista = nombre
        self.selector.configure(values=[f"{c.nombre} · {c.grado} ({c.id_curso})" for c in self.sistema.cursos])
        self.selector.current(self.sistema.cursos.index(self.sistema.curso))
        for vista, boton in self.botones.items():
            boton.configure(background="#2b466f" if vista == nombre else self.tema.NAVEGACION,
                            foreground="white" if vista == nombre else "#c7d3e8")
        for hijo in self.contenido.winfo_children():
            hijo.destroy()
        self.pantalla = self.VISTAS[nombre](self.contenido, self)
        self.pantalla.pack(fill="both", expand=True)
        self.titulo.configure(text=nombre)
        contextos = {"Inicio": "Información general de la comunidad académica",
                     "Cursos": f"{len(self.sistema.cursos)} asignaturas · Catálogo académico",
                     "Docentes": f"{len(self.sistema.docentes)} profesionales · Equipo docente",
                     "Estudiantes": f"{len(self.sistema.estudiantes)} estudiantes · Directorio y matrículas"}
        self.subtitulo.configure(text=contextos.get(nombre, f"{self.sistema.curso.nombre} · {self.sistema.sesion.tema}"))
        acciones = {"Inicio": ("Ver cursos", "abrir_cursos"),
                    "Cursos": ("+ Nuevo curso", "nuevo_curso"),
                    "Docentes": ("+ Registrar docente", "registrar_docente"),
                    "Estudiantes": ("+ Registrar estudiante", "matricular"),
                    "Tareas": ("+ Nueva tarea", "nueva_tarea"),
                    "Evaluaciones": ("Responder examen", "responder_examen")}
        texto, metodo = acciones[nombre]
        accion = getattr(self.pantalla, metodo)
        self.accion.configure(text=texto, command=accion)

    def nuevo_curso(self):
        docentes = {f"{d.codigo_institucional} · {d.nombre} {d.apellido}": d for d in self.sistema.docentes}
        opciones = tuple(docentes)
        def guardar(valores):
            self.sistema.crear_curso(valores["Código"], valores["Nombre"], valores["Grado"],
                                     valores["Unidad temática"], valores["Tema de la sesión"], docentes[valores["Docente"]])
        campos = [CampoFormulario(etiqueta) for etiqueta in ("Código", "Nombre", "Grado", "Unidad temática", "Tema de la sesión")]
        campos.append(CampoFormulario("Docente", opciones[0], opciones=opciones))
        Formulario(self, "Nuevo curso", campos, guardar, self.actualizar, "Crear curso")


def main():
    Aplicacion().mainloop()
