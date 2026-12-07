"""Paleta, tipografía y estilos compartidos por la interfaz."""
from tkinter import ttk
from tkinter.font import families, nametofont


# POO: agrupa la configuración visual en una clase con una responsabilidad concreta.
class TemaVisual:
    FONDO = "#f5f6f8"
    SUPERFICIE = "#ffffff"
    TEXTO = "#192b49"
    SECUNDARIO = "#69788e"
    BORDE = "#e2e8f1"
    AZUL = "#244f88"
    NAVEGACION = "#10253e"
    EXITO = "#187555"
    AVISO = "#9a650e"
    ERROR = "#b33946"

    def __init__(self, ventana):
        self.fuente = "Inter" if "Inter" in families(ventana) else "Segoe UI"
        nametofont("TkDefaultFont").configure(family=self.fuente, size=10)
        ventana.configure(background=self.FONDO)
        estilo = ttk.Style(ventana)
        estilo.theme_use("clam")
        estilo.configure(".", font=(self.fuente, 10))
        estilo.configure("TFrame", background=self.FONDO)
        estilo.configure("Card.TFrame", background=self.SUPERFICIE)
        estilo.configure("TLabel", background=self.FONDO, foreground=self.TEXTO)
        estilo.configure("Card.TLabel", background=self.SUPERFICIE)
        estilo.configure("Muted.TLabel", foreground=self.SECUNDARIO)
        estilo.configure("CardMuted.TLabel", background=self.SUPERFICIE, foreground=self.SECUNDARIO)
        estilo.configure("Title.TLabel", font=(self.fuente, 26, "bold"))
        estilo.configure("Section.TLabel", font=(self.fuente, 13, "bold"))
        estilo.configure("CardTitle.TLabel", background=self.SUPERFICIE, font=(self.fuente, 13, "bold"))
        estilo.configure("Eyebrow.TLabel", foreground=self.SECUNDARIO, font=(self.fuente, 9, "bold"))
        estilo.configure("CardEyebrow.TLabel", background=self.SUPERFICIE, foreground=self.SECUNDARIO, font=(self.fuente, 9, "bold"))
        estilo.configure("Error.TLabel", foreground=self.ERROR)
        estilo.configure("TButton", padding=(16, 10), background=self.SUPERFICIE, foreground=self.TEXTO, borderwidth=1, bordercolor=self.BORDE, focusthickness=2, focuscolor=self.AZUL)
        estilo.map("TButton", background=[("active", "#eaf0ff")], foreground=[("disabled", "#9da8ba")])
        estilo.configure("Primary.TButton", background=self.AZUL, foreground="white", borderwidth=0)
        estilo.map("Primary.TButton", background=[("disabled", "#9eafe3"), ("active", "#2649b5")], foreground=[("disabled", "#edf1fa"), ("!disabled", "white")])
        estilo.configure("TEntry", padding=9, fieldbackground=self.SUPERFICIE, bordercolor=self.BORDE)
        estilo.configure("TCombobox", padding=8, fieldbackground=self.SUPERFICIE, bordercolor=self.BORDE, arrowsize=14)
        estilo.map("TCombobox", fieldbackground=[("readonly", self.SUPERFICIE)], foreground=[("readonly", self.TEXTO)])
        estilo.configure("Treeview", background=self.SUPERFICIE, fieldbackground=self.SUPERFICIE, foreground=self.TEXTO, rowheight=42, borderwidth=0)
        estilo.configure("Treeview.Heading", background="#f4f7fc", foreground=self.SECUNDARIO, padding=(10, 12), relief="flat", font=(self.fuente, 9, "bold"))
        estilo.map("Treeview", background=[("selected", "#e5edff")], foreground=[("selected", "#2346a6")])
        estilo.configure("Vertical.TScrollbar", background="#d5dfed", troughcolor=self.FONDO, borderwidth=0, arrowsize=12)
