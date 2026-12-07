"""Panel institucional, catálogo de cursos y directorios de personas."""
from datetime import date
import tkinter as tk
from tkinter import ttk, messagebox

from .componentes import CampoFormulario as Campo, TablaDatos, TarjetaResumen
from .tema import TemaVisual as T
from .vistas import VistaAcademica, VistaEstudiantes


COLORES = ("#2a5b85", "#297b73", "#896338", "#705b8c", "#9a5562")


class AvatarIniciales(tk.Canvas):
    def __init__(self, parent, nombre, color=T.AZUL, tamano=46):
        super().__init__(parent, width=tamano, height=tamano, highlightthickness=0, background=T.SUPERFICIE)
        self.create_oval(1, 1, tamano-1, tamano-1, fill=color, outline=color)
        iniciales = "".join(palabra[0] for palabra in nombre.split()[:2]).upper()
        self.create_text(tamano/2, tamano/2, text=iniciales, fill="white", font=("Segoe UI", 12, "bold"))


class VistaInicio(VistaAcademica):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        hero = tk.Frame(self.cuerpo, background=T.NAVEGACION, padx=26, pady=24)
        hero.pack(fill="x", pady=(0, 24))
        tk.Label(hero, text=f"AÑO LECTIVO {date.today().year}", background=T.NAVEGACION, foreground="#9cbdcf", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Label(hero, text="Tu comunidad académica", background=T.NAVEGACION, foreground="white", font=("Segoe UI", 23, "bold")).pack(anchor="w", pady=(8, 5))
        tk.Label(hero, text=f"{len(self.sistema.estudiantes)} estudiantes · {len(self.sistema.docentes)} docentes · {len(self.sistema.cursos)} cursos", background=T.NAVEGACION, foreground="#c5d4e3").pack(anchor="w")
        sesiones = self.sistema.sesiones()
        pendientes = sum(e.estado_entrega != "CALIFICADA" for s in sesiones for t in s.tareas for e in t.entregas)
        tarjetas = ttk.Frame(self.cuerpo)
        tarjetas.pack(fill="x", pady=(0, 26))
        for i, (titulo, valor, detalle) in enumerate((("Estudiantes", len(self.sistema.estudiantes), "Personas registradas"),
                ("Docentes", len(self.sistema.docentes), "Equipo académico"), ("Cursos", len(self.sistema.cursos), "Asignaturas activas"),
                ("Por calificar", pendientes, "Entregas pendientes"))):
            tarjetas.columnconfigure(i, weight=1, uniform="metricas")
            TarjetaResumen(tarjetas, titulo, valor, detalle, COLORES[i]).grid(row=0, column=i, sticky="ew", padx=(0 if i==0 else 10, 0))
        barra = ttk.Frame(self.cuerpo)
        barra.pack(fill="x", pady=(0, 12))
        ttk.Label(barra, text="Cursos destacados", style="Section.TLabel").pack(side="left")
        ttk.Button(barra, text="Ver todos los cursos", command=lambda: app.mostrar("Cursos")).pack(side="right")
        cursos = ttk.Frame(self.cuerpo)
        cursos.pack(fill="x", pady=(0, 24))
        for i, curso in enumerate(self.sistema.cursos[:4]):
            cursos.columnconfigure(i%2, weight=1, uniform="cursos")
            TarjetaCurso(cursos, curso, i, lambda c=curso: self.abrir_curso(c)).grid(row=i//2, column=i%2, sticky="nsew", padx=(0, 10), pady=(0, 10))
        ttk.Label(self.cuerpo, text="Próximas fechas de entrega", style="Section.TLabel").pack(anchor="w", pady=(0, 12))
        tareas = sorted([(c, t) for c in self.sistema.cursos for u in c.unidades for s in u.sesiones for t in s.tareas], key=lambda par: par[1].fecha_limite)[:6]
        TablaDatos(self.cuerpo, [("ACTIVIDAD", 260), ("CURSO", 180), ("FECHA LÍMITE", 130)],
                   [(t.titulo, c.nombre, t.fecha_limite.strftime("%d/%m/%Y")) for c,t in tareas],
                   tareas, "Todavía no hay actividades", altura=4).pack(fill="x")
        self.finalizar()

    def abrir_curso(self, curso):
        if self.app.activar_curso(curso):
            self.app.mostrar("Tareas")

    def abrir_cursos(self):
        self.app.mostrar("Cursos")


class TarjetaCurso(ttk.Frame):
    def __init__(self, parent, curso, indice, abrir):
        super().__init__(parent, style="Card.TFrame", padding=20)
        color = COLORES[indice % len(COLORES)]
        cabecera = ttk.Frame(self, style="Card.TFrame")
        cabecera.pack(fill="x")
        AvatarIniciales(cabecera, curso.nombre, color).pack(side="left", padx=(0, 12))
        texto = ttk.Frame(cabecera, style="Card.TFrame")
        texto.pack(side="left", fill="x", expand=True)
        nombre = ttk.Label(texto, text=curso.nombre, style="CardTitle.TLabel", wraplength=220)
        nombre.pack(anchor="w")
        texto.bind("<Configure>", lambda event: nombre.configure(wraplength=max(80,event.width)))
        ttk.Label(texto, text=f"{curso.id_curso} · Grado {curso.grado}", style="CardMuted.TLabel").pack(anchor="w", pady=(4, 0))
        ttk.Label(self, text=f"{curso.docente.nombre} {curso.docente.apellido}" if curso.docente else "Sin docente", style="Card.TLabel").pack(anchor="w", pady=(18, 8))
        pie = ttk.Frame(self, style="Card.TFrame")
        pie.pack(fill="x")
        ttk.Label(pie, text=f"{len(curso.estudiantes)} estudiantes", style="CardMuted.TLabel").pack(side="left")
        ttk.Button(pie, text="Abrir curso", command=abrir).pack(side="right")


class VistaCursos(VistaAcademica):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.busqueda = tk.StringVar()
        ttk.Entry(self.cuerpo, textvariable=self.busqueda).pack(fill="x", pady=(0, 8))
        ttk.Label(self.cuerpo, text="Buscar por curso, código o docente", style="Muted.TLabel").pack(anchor="w", pady=(0, 16))
        self.catalogo = ttk.Frame(self.cuerpo)
        self.catalogo.pack(fill="x")
        self.busqueda.trace_add("write", lambda *_: self.renderizar())
        self.renderizar()

    def renderizar(self):
        for hijo in self.catalogo.winfo_children():
            hijo.destroy()
        consulta = self.busqueda.get().casefold().strip()
        cursos = [c for c in self.sistema.cursos if consulta in f"{c.nombre} {c.id_curso} {c.docente}".casefold()]
        for i, curso in enumerate(cursos):
            self.catalogo.columnconfigure(i%2, weight=1, uniform="catalogo")
            TarjetaCurso(self.catalogo, curso, self.sistema.cursos.index(curso), lambda c=curso: self.abrir(c)).grid(row=i//2, column=i%2, sticky="nsew", padx=(0, 10), pady=(0, 12))
        if not cursos:
            ttk.Label(self.catalogo, text="No se encontraron cursos.").pack(pady=30)
        self.finalizar()

    def abrir(self, curso):
        if self.app.activar_curso(curso):
            self.app.mostrar("Tareas")

    def nuevo_curso(self):
        self.app.nuevo_curso()


class VistaDocentes(VistaAcademica):
    def __init__(self, parent, app):
        super().__init__(parent, app)
        self.busqueda = tk.StringVar()
        ttk.Entry(self.cuerpo, textvariable=self.busqueda).pack(fill="x", pady=(0, 8))
        ttk.Label(self.cuerpo, text="Buscar por nombre, código o especialidad", style="Muted.TLabel").pack(anchor="w", pady=(0, 16))
        self.directorio = ttk.Frame(self.cuerpo)
        self.directorio.pack(fill="x")
        self.busqueda.trace_add("write", lambda *_: self.renderizar())
        self.renderizar()

    def renderizar(self):
        for hijo in self.directorio.winfo_children():
            hijo.destroy()
        consulta = self.busqueda.get().casefold().strip()
        docentes = [d for d in self.sistema.docentes if consulta in f"{d} {d.especialidad}".casefold()]
        for i, docente in enumerate(docentes):
            self.directorio.columnconfigure(i%2, weight=1, uniform="docentes")
            tarjeta = ttk.Frame(self.directorio, style="Card.TFrame", padding=20)
            tarjeta.grid(row=i//2, column=i%2, sticky="nsew", padx=(0,10), pady=(0,12))
            AvatarIniciales(tarjeta, f"{docente.nombre} {docente.apellido}", COLORES[i%5]).pack(anchor="w")
            nombre = ttk.Label(tarjeta, text=f"{docente.nombre} {docente.apellido}", style="CardTitle.TLabel", wraplength=260)
            nombre.pack(anchor="w", pady=(12,4))
            for texto in (docente.especialidad, docente.correo, f"Cursos asignados · {len(docente.cursos)} · {docente.codigo_institucional}"):
                ttk.Label(tarjeta, text=texto, style="CardMuted.TLabel", wraplength=260).pack(anchor="w", pady=3)
            ttk.Button(tarjeta, text="Ver cursos", command=lambda d=docente: self.ver_cursos(d)).pack(anchor="w", pady=(10,0))
        if not docentes:
            ttk.Label(self.directorio, text="No se encontraron docentes.").pack(pady=30)
        self.finalizar()

    def ver_cursos(self, docente):
        self.app.mostrar("Cursos")
        self.app.pantalla.busqueda.set(docente.codigo_institucional)

    def registrar_docente(self):
        def guardar(v):
            self.sistema.registrar_docente(v["Código"], v["Nombre"], v["Apellido"], v["Correo"], v["Contraseña"], v["Especialidad"])
        self.formulario("Registrar docente", [Campo("Código"),Campo("Nombre"),Campo("Apellido"),Campo("Correo",tipo="correo"),
                         Campo("Contraseña",tipo="clave"),Campo("Especialidad")], guardar, "Registrar docente")


# POO: reutiliza la gestión de estudiantes y especializa su presentación como directorio.
class VistaDirectorioEstudiantes(VistaEstudiantes):
    def _construir(self):
        filtros = ttk.Frame(self.cuerpo)
        filtros.pack(fill="x", pady=(0,10))
        self.busqueda = tk.StringVar()
        self.curso_filtro = tk.StringVar(value="Todos los cursos")
        self.seccion_filtro = tk.StringVar(value="Todas")
        ttk.Entry(filtros, textvariable=self.busqueda, width=22).pack(side="left", fill="x", expand=True, padx=(0,10))
        self.opciones_curso = {f"{c.id_curso} · {c.nombre}": c for c in self.sistema.cursos}
        ttk.Combobox(filtros, textvariable=self.curso_filtro, values=("Todos los cursos", *self.opciones_curso), state="readonly", width=24).pack(side="left", padx=(0,10))
        ttk.Combobox(filtros, textvariable=self.seccion_filtro, values=("Todas", *sorted({e.seccion for e in self.sistema.estudiantes})), state="readonly", width=8).pack(side="left")
        ttk.Label(self.cuerpo, text="Busca por nombre o código y filtra por curso o sección.", style="Muted.TLabel").pack(anchor="w", pady=(0,14))
        acciones = ttk.Frame(self.cuerpo)
        acciones.pack(fill="x", pady=(0,12))
        self.total = ttk.Label(acciones, style="Muted.TLabel")
        self.total.pack(side="left")
        ttk.Button(acciones, text="Ver ficha", command=self.ver_ficha).pack(side="right")
        ttk.Button(acciones, text="Registrar asistencia", command=self.registrar_asistencia).pack(side="right", padx=8)
        self.contenedor_tabla = ttk.Frame(self.cuerpo)
        self.contenedor_tabla.pack(fill="x")
        for variable in (self.busqueda,self.curso_filtro,self.seccion_filtro):
            variable.trace_add("write",lambda *_:self.renderizar())
        self.renderizar()

    def renderizar(self):
        for hijo in self.contenedor_tabla.winfo_children():
            hijo.destroy()
        consulta=self.busqueda.get().strip().casefold()
        curso=self.opciones_curso.get(self.curso_filtro.get())
        estudiantes=[e for e in self.sistema.estudiantes if consulta in f"{e}".casefold()
                     and (curso is None or e in curso.estudiantes)
                     and (self.seccion_filtro.get()=="Todas" or e.seccion==self.seccion_filtro.get())]
        self.total.configure(text=f"{len(estudiantes)} de {len(self.sistema.estudiantes)} estudiantes")
        estados={a.estudiante.codigo_institucional:a.estado for a in self.sesion.asistencias}
        self.tabla=TablaDatos(self.contenedor_tabla,[("CÓDIGO",100),("ESTUDIANTE",230),("SECCIÓN",80),("CURSOS",80),("ASISTENCIA ACTIVA",155)],
                              [(e.codigo_institucional,f"{e.nombre} {e.apellido}",e.seccion,len(e.ver_cursos()),estados.get(e.codigo_institucional,"Sin registro")) for e in estudiantes],
                              estudiantes,"No se encontraron estudiantes",altura=9)
        self.tabla.pack(fill="x")
        self.tabla.tree.bind("<Double-1>",lambda _:self.ver_ficha())
        self.finalizar()

    def registrar_asistencia(self):
        estudiante=self.tabla.seleccionado()
        if estudiante is not None and estudiante not in self.sistema.curso.estudiantes:
            messagebox.showinfo("Selecciona su curso", "Cambia al curso en el que está matriculado para registrar asistencia.",parent=self.app)
            return
        super().registrar_asistencia()

    def ver_ficha(self):
        estudiante=self.seleccionar(self.tabla,"Selecciona un estudiante para ver su ficha.")
        if estudiante is None:
            return
        FichaEstudiante(self.app, estudiante)


class FichaEstudiante(tk.Toplevel):
    def __init__(self, app, estudiante):
        super().__init__(app)
        self.title("Ficha del estudiante")
        self.transient(app)
        self.geometry("580x540")
        self.configure(background=T.FONDO)
        cabecera=ttk.Frame(self,padding=24)
        cabecera.pack(fill="x")
        AvatarIniciales(cabecera,f"{estudiante.nombre} {estudiante.apellido}").pack(side="left",padx=(0,16))
        texto=ttk.Frame(cabecera)
        texto.pack(side="left")
        ttk.Label(texto,text=f"{estudiante.nombre} {estudiante.apellido}",style="Section.TLabel").pack(anchor="w")
        ttk.Label(texto,text=f"{estudiante.codigo_institucional} · {estudiante.grado} · Sección {estudiante.seccion}",style="Muted.TLabel").pack(anchor="w",pady=5)
        ttk.Label(self,text=estudiante.correo,padding=(24,0)).pack(anchor="w")
        ttk.Label(self,text="Cursos matriculados",style="Section.TLabel",padding=(24,18)).pack(anchor="w")
        TablaDatos(self,[("CURSO",240),("DOCENTE",220)],[(c.nombre,str(c.docente)) for c in estudiante.ver_cursos()],
                   estudiante.ver_cursos(),"Sin matrículas",altura=4).pack(fill="both",expand=True,padx=24)
        self.error=ttk.Label(self,style="Error.TLabel",wraplength=500,padding=(24,8))
        self.error.pack(fill="x")
        botones=ttk.Frame(self,padding=20)
        botones.pack(fill="x")
        def matricular():
            try:
                app.sistema.matricular_existente(estudiante)
            except ValueError as exc:
                self.error.configure(text=str(exc))
                return
            self.destroy()
            app.actualizar()
        ttk.Button(botones,text="Matricular en curso activo",command=matricular,style="Primary.TButton").pack(side="right")
        ttk.Button(botones,text="Cerrar",command=self.destroy).pack(side="left")
        self.grab_set()
