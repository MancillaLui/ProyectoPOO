"""Inicia la aplicación web, el escritorio o la demostración de consola."""

from argparse import ArgumentParser
from importlib.util import find_spec
from pathlib import Path
import subprocess
import sys


def main():
    parser = ArgumentParser(description="Sistema de gestión académica")
    modo = parser.add_mutually_exclusive_group()
    modo.add_argument("--demo", action="store_true", help="Ejecuta la demostración en consola")
    modo.add_argument("--escritorio", action="store_true", help="Abre la interfaz Tkinter")
    parser.add_argument("--puerto", type=int, default=8000, help="Puerto de la aplicación web local")
    parser.add_argument("--sin-navegador", action="store_true", help="Inicia la web sin abrir una pestaña")
    args = parser.parse_args()
    if args.demo:
        from .demo import main as ejecutar
    elif args.escritorio:
        from .interfaz.aplicacion import main as ejecutar
    else:
        if find_spec("fastapi") is None:
            raiz = Path(__file__).resolve().parents[1]
            candidatos = [raiz / ".venv" / "Scripts" / "python.exe", raiz / ".venv" / "bin" / "python"]
            for interprete in candidatos:
                if interprete.is_file() and interprete.resolve() != Path(sys.executable).resolve():
                    resultado = subprocess.run([str(interprete), "-m", "gestion_academica", *sys.argv[1:]], cwd=raiz)
                    raise SystemExit(resultado.returncode)
            parser.exit(1, "Instala las dependencias con python -m pip install -r requirements.txt\n")
        from .web.servidor import iniciar

        iniciar(args.puerto, abrir_navegador=not args.sin_navegador)
        return
    ejecutar()


if __name__ == "__main__":
    main()
