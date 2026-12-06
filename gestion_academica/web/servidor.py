"""Arranque local con React servido desde el mismo origen que la API."""
from pathlib import Path
import socket
from threading import Timer
import webbrowser

import uvicorn

from .api import crear_app


def iniciar(puerto=8000, abrir_navegador=True):
    if not 1024 <= puerto <= 65535:
        raise SystemExit("Elige un puerto entre 1024 y 65535.")
    frontend = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if not (frontend / "index.html").is_file():
        raise SystemExit("Prepara React desde la raíz del proyecto con npm --prefix frontend install y npm --prefix frontend run build.")
    with socket.socket() as prueba:
        try:
            prueba.bind(("127.0.0.1", puerto))
        except OSError:
            raise SystemExit(f"El puerto {puerto} está ocupado. Usa --puerto con otro número.") from None
    app = crear_app()
    url = f"http://127.0.0.1:{puerto}"
    print(f"Aula está disponible en {url}", flush=True)
    if abrir_navegador:
        temporizador = Timer(1.5, lambda: webbrowser.open(url))
        temporizador.daemon = True
        temporizador.start()
    uvicorn.run(app, host="127.0.0.1", port=puerto, log_level="info")
