"""Archivos entregados a través del navegador y descargables desde Aula."""
from pathlib import Path
import re
from uuid import uuid4


# POO: encapsula la carpeta administrada y sus operaciones de archivos.
class AlmacenArchivos:
    LIMITE = 25 * 1024 * 1024

    def __init__(self, carpeta):
        self.carpeta = Path(carpeta).resolve()
        self.carpeta.mkdir(parents=True, exist_ok=True)

    def guardar(self, archivo):
        nombre = re.sub(r"[^\w. -]", "_", (archivo.filename or "entrega").replace("\\", "/").split("/")[-1])[:150]
        destino = self.carpeta / f"{uuid4().hex}_{nombre or 'entrega'}"
        tamano = 0
        try:
            with destino.open("xb") as salida:
                while bloque := archivo.file.read(1024 * 1024):
                    tamano += len(bloque)
                    if tamano > self.LIMITE:
                        raise ValueError("El archivo supera el límite de 25 MB.")
                    salida.write(bloque)
            if tamano == 0:
                raise ValueError("El archivo está vacío.")
        except Exception:
            destino.unlink(missing_ok=True)
            raise
        return str(destino)

    def disponible(self, referencia):
        ruta = Path(referencia).resolve()
        return ruta.parent == self.carpeta and ruta.is_file()

    def nombre_original(self, referencia):
        nombre = Path(referencia.replace("\\", "/")).name
        if self.disponible(referencia):
            return nombre.split("_", 1)[-1]
        return nombre

    def eliminar(self, referencia):
        if self.disponible(referencia):
            Path(referencia).unlink(missing_ok=True)
