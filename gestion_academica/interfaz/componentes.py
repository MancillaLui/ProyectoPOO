"""Componentes gráficos reutilizables y validación de entradas."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date
import math
import tkinter as tk
from tkinter import ttk

from .tema import TemaVisual as T


class PanelDesplazable(ttk.Frame):
    """Ajusta el contenido al ancho disponible y permite recorrerlo verticalmente."""

    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, background=T.FONDO, highlightthickness=0)
        barra = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        self.contenido = ttk.Frame(self.canvas)
        self._item = self.canvas.create_window(0, 0, anchor="nw", window=self.contenido)
        self.contenido.bind("<Configure>", self._ajustar_region)
        self.canvas.bind("<Configure>", self._ajustar_ancho)
        self.canvas.bind("<MouseWheel>", self._rueda)

    def _ajustar_region(self, _event):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _ajustar_ancho(self, event):
        self.canvas.itemconfigure(self._item, width=event.width)

    def _rueda(self, event):
        if self.contenido.winfo_height() > self.canvas.winfo_height():
            self.canvas.yview_scroll(int(-event.delta / 120), "units")

    def mostrar_control(self, control):
        """Mantiene visible el campo enfocado y el espacio de su validación."""
        self.update_idletasks()
        alto = self.contenido.winfo_height()
        inicio = self.canvas.canvasy(0)
        arriba = control.winfo_rooty() - self.contenido.winfo_rooty() - 30
        abajo = arriba + control.winfo_height() + 65
        if arriba < inicio:
            self.canvas.yview_moveto(max(0, arriba) / max(1, alto))
        elif abajo > inicio + self.canvas.winfo_height():
            self.canvas.yview_moveto(max(0, abajo - self.canvas.winfo_height()) / max(1, alto))

    def enlazar_rueda(self):
        """Permite desplazar desde etiquetas y espacios del contenido."""
        def enlazar(widget):
            if not isinstance(widget, (ttk.Treeview, tk.Text, ttk.Combobox)):
                widget.bind("<MouseWheel>", self._rueda)
            for hijo in widget.winfo_children():
                enlazar(hijo)
        enlazar(self.contenido)


class TarjetaResumen(tk.Frame):
    def __init__(self, parent, etiqueta, valor, detalle, color=T.AZUL):
        super().__init__(parent, background=T.SUPERFICIE, padx=20, pady=18,
                         highlightbackground=T.BORDE, highlightthickness=1)
        tk.Label(self, text=etiqueta, background=T.SUPERFICIE, foreground=T.SECUNDARIO).pack(anchor="w")
        tk.Label(self, text=str(valor), font=("Segoe UI", 30, "bold"), background=T.SUPERFICIE, foreground=color).pack(anchor="w", pady=(6, 2))
        tk.Label(self, text=detalle, background=T.SUPERFICIE, foreground=T.SECUNDARIO, font=("Segoe UI", 9)).pack(anchor="w")


class TablaDatos(ttk.Frame):
    """Presenta objetos asociados a filas, estados y un mensaje para listas vacías."""

    def __init__(self, parent, columnas, filas, objetos, titulo_vacio,
                 accion_vacia=None, texto_accion="", estados=None, altura=5):
        super().__init__(parent, style="Card.TFrame", padding=1)
        self.objetos = list(objetos)
        self.tree = ttk.Treeview(self, columns=[str(i) for i in range(len(columnas))],
                                 show="headings", selectmode="browse", height=altura)
        for i, (nombre, ancho) in enumerate(columnas):
            self.tree.heading(str(i), text=nombre)
            self.tree.column(str(i), width=ancho, minwidth=60, stretch=True)
        colores = {"PRESENTE": T.EXITO, "CALIFICADA": T.EXITO, "Revisado": T.EXITO,
                   "TARDANZA": T.AVISO, "TARDIA": T.AVISO, "Pendiente de revisión": T.AVISO,
                   "AUSENTE": T.ERROR}
        for estado, color in colores.items():
            self.tree.tag_configure(estado, foreground=color)
        self.tree.tag_configure("alterna", background="#f8faff")
        for i, fila in enumerate(filas):
            tags = ["alterna"] if i % 2 else []
            if estados:
                tags.append(estados[i])
            self.tree.insert("", "end", iid=str(i), values=fila, tags=tags)
        if self.objetos:
            self.tree.grid(row=0, column=0, sticky="nsew")
            vertical = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
            vertical.grid(row=0, column=1, sticky="ns")
            horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview)
            horizontal.grid(row=1, column=0, sticky="ew")
            self.tree.configure(yscrollcommand=vertical.set, xscrollcommand=horizontal.set)
            self.tree.selection_set("0")
        else:
            vacio = ttk.Frame(self, style="Card.TFrame", padding=28)
            vacio.grid(row=0, column=0, sticky="ew")
            ttk.Label(vacio, text=titulo_vacio, style="CardTitle.TLabel", wraplength=480).pack(pady=(0, 12))
            if accion_vacia:
                ttk.Button(vacio, text=texto_accion, style="Primary.TButton", command=accion_vacia).pack()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

    def seleccionado(self):
        seleccion = self.tree.selection()
        return self.objetos[int(seleccion[0])] if seleccion else None


# POO: dataclass genera la inicialización; el objeto reúne datos y validación del campo.
@dataclass
class CampoFormulario:
    etiqueta: str
    valor: str = ""
    tipo: str = "texto"
    opciones: tuple[str, ...] = ()
    obligatorio: bool = True
    minimo: float = 0
    maximo: float = 20

    def validar(self, valor):
        if not valor:
            if self.obligatorio:
                raise ValueError("Completa este campo.")
            return
        if self.tipo == "correo" and ("@" not in valor or not all(valor.split("@", 1))):
            raise ValueError("Ingresa un correo válido.")
        if self.tipo == "fecha":
            try:
                date.fromisoformat(valor)
            except ValueError:
                raise ValueError("Usa una fecha válida con formato AAAA-MM-DD.") from None
        if self.tipo == "numero":
            try:
                numero = float(valor)
            except ValueError:
                raise ValueError("Ingresa un valor numérico.") from None
            if not math.isfinite(numero) or not self.minimo <= numero <= self.maximo:
                raise ValueError(f"Ingresa un valor entre {self.minimo:g} y {self.maximo:g}.")
        if self.opciones and valor not in self.opciones:
            raise ValueError("Selecciona una de las opciones disponibles.")


# POO: hereda un diálogo y compone controles reutilizables para sus campos.
class Formulario(tk.Toplevel):
    """Diálogo con campos tipados, errores locales y acciones siempre visibles."""

    def __init__(self, parent, titulo, campos, guardar, al_guardar, texto_guardar="Guardar"):
        super().__init__(parent)
        self.withdraw()
        self.title(titulo)
        self.transient(parent)
        self.configure(background=T.FONDO)
        self.campos = campos
        self.guardar = guardar
        self.al_guardar = al_guardar
        self.controles = {}
        self.errores = {}
        self.variables = {}
        self._ventana_anterior = self.grab_current()
        self.protocol("WM_DELETE_WINDOW", self.cancelar)
        ttk.Label(self, text=titulo, style="Section.TLabel", padding=(24, 20)).pack(anchor="w")
        panel = PanelDesplazable(self)
        panel.pack(fill="both", expand=True, padx=(24, 12))
        contenido = panel.contenido
        for campo in campos:
            ttk.Label(contenido, text=campo.etiqueta, wraplength=460).pack(anchor="w", pady=(8, 6))
            variable = tk.StringVar(value=campo.valor)
            self.variables[campo.etiqueta] = variable
            if campo.tipo == "multilinea":
                control = tk.Text(contenido, height=4, wrap="word", font=("Segoe UI", 10),
                                   background=T.SUPERFICIE, foreground=T.TEXTO, relief="solid", bd=1,
                                   padx=10, pady=10, width=45, undo=True)
                control.insert("1.0", campo.valor)
            elif campo.opciones:
                control = ttk.Combobox(contenido, textvariable=variable, values=campo.opciones, state="readonly")
            else:
                control = ttk.Entry(contenido, textvariable=variable, show="*" if campo.tipo == "clave" else "")
            control.pack(fill="x", padx=(0, 10))
            control.bind("<FocusIn>", lambda _event, widget=control: panel.mostrar_control(widget))
            self.controles[campo.etiqueta] = control
            error = ttk.Label(contenido, text="", style="Error.TLabel", wraplength=460)
            error.pack(anchor="w", pady=(3, 2))
            self.errores[campo.etiqueta] = error
        self.error_general = ttk.Label(self, text="", style="Error.TLabel", wraplength=470, padding=(24, 0))
        self.error_general.pack(fill="x")
        acciones = ttk.Frame(self, padding=20)
        acciones.pack(fill="x")
        ttk.Button(acciones, text=texto_guardar, style="Primary.TButton", command=self.confirmar).pack(side="right")
        ttk.Button(acciones, text="Cancelar", command=self.cancelar).pack(side="right", padx=10)
        self.bind("<Escape>", lambda _event: self.cancelar())
        self.update_idletasks()
        ancho = min(560, self.winfo_screenwidth() - 40)
        alto = min(contenido.winfo_reqheight() + 190, 690, self.winfo_screenheight() - 90)
        alto = max(340, alto)
        x = max(0, min(parent.winfo_rootx() + (parent.winfo_width() - ancho) // 2, self.winfo_screenwidth() - ancho))
        y = max(0, min(parent.winfo_rooty() + (parent.winfo_height() - alto) // 2, self.winfo_screenheight() - alto - 40))
        self.geometry(f"{ancho}x{alto}+{x}+{y}")
        self.minsize(480, 320)
        self.deiconify()
        panel.enlazar_rueda()
        self.grab_set()
        if campos:
            self.controles[campos[0].etiqueta].focus_set()

    def confirmar(self):
        valores = {}
        primer_error = None
        self.error_general.configure(text="")
        for campo in self.campos:
            control = self.controles[campo.etiqueta]
            valor = control.get("1.0", "end-1c").strip() if campo.tipo == "multilinea" else self.variables[campo.etiqueta].get().strip()
            valores[campo.etiqueta] = valor
            self.errores[campo.etiqueta].configure(text="")
            try:
                campo.validar(valor)
            except ValueError as exc:
                self.errores[campo.etiqueta].configure(text=str(exc))
                if primer_error is None:
                    primer_error = control
        if primer_error is not None:
            primer_error.focus_set()
            return
        try:
            self.guardar(valores)
        except ValueError as exc:
            self.error_general.configure(text=str(exc))
            return
        self.cancelar()
        self.al_guardar()

    def cancelar(self):
        anterior = self._ventana_anterior
        self.destroy()
        if anterior is not None and anterior.winfo_exists():
            anterior.grab_set()
