"""Sesiones revocables y autorización de los roles del dominio."""
import hashlib
import secrets
import time

from ..modelos.usuarios import Administrador, Docente, Estudiante
from ..persistencia.conexion import BaseDatos


# POO: herencia de Exception para representar errores propios de autorización.
class ErrorAcceso(Exception):
    def __init__(self, codigo, mensaje):
        super().__init__(mensaje)
        self.status_code, self.detail = codigo, mensaje


# POO: encapsula el ciclo de vida de sesiones y colabora con BaseDatos y Usuario.
class ServicioAutenticacion:
    COOKIE = 'aula_sesion'
    DURACION = 8 * 60 * 60

    def __init__(self, ruta):
        self.base = BaseDatos(ruta)

    @staticmethod
    def huella(token):
        return hashlib.sha256(token.encode()).hexdigest()

    def iniciar(self, sistema, codigo, contrasenia):
        usuario = next((u for u in sistema.usuarios if u.codigo_institucional == codigo), None)
        if usuario is None or not usuario.autenticar(codigo, contrasenia):
            raise ErrorAcceso(401, 'Código o contraseña incorrectos, o cuenta desactivada.')
        token = secrets.token_urlsafe(32)
        with self.base.conectar() as db:
            db.execute('DELETE FROM sesiones_acceso WHERE vence < ?', (time.time(),))
            db.execute('INSERT INTO sesiones_acceso VALUES (?,?,?)',
                       (self.huella(token), codigo, time.time() + self.DURACION))
        return token, usuario

    def identificar(self, sistema, token):
        with self.base.conectar() as db:
            fila = db.execute('SELECT usuario FROM sesiones_acceso WHERE token=? AND vence>?',
                              (self.huella(token or ''), time.time())).fetchone()
        usuario = next((u for u in sistema.usuarios if fila and u.codigo_institucional == fila[0] and u.activo), None)
        if usuario is None:
            raise ErrorAcceso(401, 'Inicia sesión para continuar.')
        return usuario

    def cerrar(self, token):
        with self.base.conectar() as db:
            db.execute('DELETE FROM sesiones_acceso WHERE token=?', (self.huella(token or ''),))


# POO: concentra la política de roles; isinstance selecciona reglas por tipo explícito.
class PoliticaAcceso:
    @staticmethod
    def cursos(sistema, usuario):
        if isinstance(usuario, Administrador):
            return sistema.cursos
        if isinstance(usuario, Docente):
            return [c for c in usuario.cursos if c.activo]
        return [c for c in usuario.ver_cursos() if c.activo]

    @classmethod
    def autorizar(cls, sistema, usuario, ruta, metodo, curso=None, estudiante=None):
        if isinstance(usuario, Administrador):
            return
        if curso and curso not in cls.cursos(sistema, usuario):
            raise ErrorAcceso(403, 'No tienes acceso a este curso.')
        if metodo == 'GET' and ruta not in ('respaldos',):
            return
        docentes = {'asistencias', 'tareas', 'entregas/calificacion', 'examenes', 'examenes/revision', 'unidades', 'sesiones'}
        if isinstance(usuario, Docente) and curso and ruta in docentes:
            return
        if isinstance(usuario, Estudiante) and curso and ruta in {'entregas', 'examenes/respuestas'} and estudiante == usuario.codigo_institucional:
            return
        raise ErrorAcceso(403, 'Tu rol no permite realizar esta operación.')
