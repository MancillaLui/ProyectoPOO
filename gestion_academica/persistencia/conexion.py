"""Conexión y esquema relacional de Aula."""
from pathlib import Path
import sqlite3
from contextlib import contextmanager


# POO: encapsula la ruta, el esquema y la apertura de conexiones SQLite.
class BaseDatos:
    RUTA_PREDETERMINADA = Path(__file__).resolve().parents[2] / "datos" / "aula.db"

    def __init__(self, ruta=None):
        self.ruta = Path(ruta) if ruta is not None else self.RUTA_PREDETERMINADA
        self.ruta.parent.mkdir(parents=True, exist_ok=True)
        with self.conectar() as conexion:
            conexion.executescript(ESQUEMA)
            for tabla in ("usuarios", "cursos"):
                columnas = {r[1] for r in conexion.execute(f"PRAGMA table_info({tabla})")}
                if "activo" not in columnas:
                    conexion.execute(f"ALTER TABLE {tabla} ADD COLUMN activo INTEGER NOT NULL DEFAULT 1")

    @contextmanager
    def conectar(self):
        conexion = sqlite3.connect(self.ruta, timeout=5)
        conexion.row_factory = sqlite3.Row
        conexion.execute("PRAGMA foreign_keys = ON")
        try:
            with conexion:
                yield conexion
        finally:
            conexion.close()


ESQUEMA = """
CREATE TABLE IF NOT EXISTS estado (
    id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL,
    curso_activo TEXT, administrador TEXT NOT NULL, docente_defecto TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS usuarios (
    codigo TEXT PRIMARY KEY, rol TEXT NOT NULL CHECK(rol IN ('Administrador','Docente','Estudiante')),
    nombre TEXT NOT NULL, apellido TEXT NOT NULL, correo TEXT NOT NULL,
    credencial TEXT NOT NULL, especialidad TEXT, grado TEXT, seccion TEXT, nivel TEXT
);
CREATE TABLE IF NOT EXISTS cursos (
    codigo TEXT PRIMARY KEY, nombre TEXT NOT NULL, grado TEXT NOT NULL,
    docente TEXT REFERENCES usuarios(codigo)
);
CREATE TABLE IF NOT EXISTS matriculas (
    curso TEXT REFERENCES cursos(codigo), estudiante TEXT REFERENCES usuarios(codigo),
    PRIMARY KEY(curso,estudiante)
);
CREATE TABLE IF NOT EXISTS unidades (
    pk INTEGER PRIMARY KEY, curso TEXT NOT NULL REFERENCES cursos(codigo),
    codigo TEXT NOT NULL, titulo TEXT NOT NULL, orden INTEGER NOT NULL,
    UNIQUE(curso,codigo)
);
CREATE TABLE IF NOT EXISTS sesiones (
    pk INTEGER PRIMARY KEY, unidad INTEGER NOT NULL REFERENCES unidades(pk),
    codigo TEXT NOT NULL, fecha TEXT NOT NULL, tema TEXT NOT NULL, UNIQUE(unidad,codigo)
);
CREATE TABLE IF NOT EXISTS asistencias (
    pk INTEGER PRIMARY KEY, sesion INTEGER NOT NULL REFERENCES sesiones(pk),
    codigo TEXT NOT NULL, fecha TEXT NOT NULL, estado TEXT NOT NULL,
    estudiante TEXT NOT NULL REFERENCES usuarios(codigo), UNIQUE(sesion,codigo)
);
CREATE TABLE IF NOT EXISTS materiales (
    pk INTEGER PRIMARY KEY, sesion INTEGER NOT NULL REFERENCES sesiones(pk),
    codigo TEXT NOT NULL, titulo TEXT NOT NULL, formato TEXT NOT NULL, archivo TEXT NOT NULL,
    UNIQUE(sesion,codigo)
);
CREATE TABLE IF NOT EXISTS tareas (
    pk INTEGER PRIMARY KEY, sesion INTEGER NOT NULL REFERENCES sesiones(pk),
    codigo TEXT NOT NULL, titulo TEXT NOT NULL, descripcion TEXT NOT NULL,
    fecha_limite TEXT NOT NULL, UNIQUE(sesion,codigo)
);
CREATE TABLE IF NOT EXISTS entregas (
    pk INTEGER PRIMARY KEY, tarea INTEGER NOT NULL REFERENCES tareas(pk),
    codigo TEXT NOT NULL, estudiante TEXT NOT NULL REFERENCES usuarios(codigo),
    archivo TEXT NOT NULL, fecha TEXT, estado TEXT NOT NULL,
    nota REAL NOT NULL CHECK(nota BETWEEN 0 AND 20), observaciones TEXT NOT NULL,
    UNIQUE(tarea,codigo)
);
CREATE TABLE IF NOT EXISTS examenes (
    pk INTEGER PRIMARY KEY, sesion INTEGER NOT NULL REFERENCES sesiones(pk),
    codigo TEXT NOT NULL, titulo TEXT NOT NULL, duracion INTEGER NOT NULL, UNIQUE(sesion,codigo)
);
CREATE TABLE IF NOT EXISTS preguntas (
    pk INTEGER PRIMARY KEY, examen INTEGER NOT NULL REFERENCES examenes(pk),
    codigo TEXT NOT NULL, tipo TEXT NOT NULL, enunciado TEXT NOT NULL, puntaje REAL NOT NULL,
    correcta TEXT, opciones TEXT, criterio TEXT, UNIQUE(examen,codigo)
);
CREATE TABLE IF NOT EXISTS rendiciones (
    pk INTEGER PRIMARY KEY, examen INTEGER NOT NULL REFERENCES examenes(pk),
    codigo TEXT NOT NULL, estudiante TEXT NOT NULL REFERENCES usuarios(codigo),
    inicio TEXT NOT NULL, fin TEXT, nota REAL NOT NULL, revisada INTEGER NOT NULL,
    UNIQUE(examen,codigo)
);
CREATE TABLE IF NOT EXISTS respuestas (
    pk INTEGER PRIMARY KEY, rendicion INTEGER NOT NULL REFERENCES rendiciones(pk),
    pregunta INTEGER NOT NULL REFERENCES preguntas(pk), texto TEXT NOT NULL, puntaje REAL NOT NULL
);
"""

ESQUEMA += """
CREATE TABLE IF NOT EXISTS sesiones_acceso (
    token TEXT PRIMARY KEY, usuario TEXT NOT NULL, vence REAL NOT NULL
);
"""
