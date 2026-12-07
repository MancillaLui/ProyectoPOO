"""Respaldo portable verificable de SQLite y archivos de entregas."""
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path, PurePosixPath
import shutil
import sqlite3
from contextlib import contextmanager
from tempfile import TemporaryDirectory
from uuid import uuid4
from zipfile import ZipFile, BadZipFile, ZIP_DEFLATED

from ..persistencia.repositorios import RepositorioSistema


@contextmanager
def conexion(ruta):
    db = sqlite3.connect(ruta)
    try:
        with db:
            yield db
    finally:
        db.close()


# POO: recibe el almacén de archivos como colaborador y encapsula la recuperación.
class GestorRespaldos:
    LIMITE = 250 * 1024 * 1024

    def __init__(self, ruta, archivos):
        self.ruta, self.archivos = Path(ruta), archivos

    def crear(self):
        salida = BytesIO()
        with TemporaryDirectory() as temporal:
            copia = Path(temporal) / 'aula.db'
            with conexion(self.ruta) as origen, conexion(copia) as destino:
                origen.backup(destino)
            sistema = RepositorioSistema(copia).cargar()
            with conexion(copia) as db:
                db.execute('DELETE FROM sesiones_acceso')
            contenidos = {'aula.db': copia.read_bytes()}
            for sesion in sistema.sesiones():
                for tarea in sesion.tareas:
                    for entrega in tarea.entregas:
                        archivo = entrega.archivo_enviado
                        if self.archivos.disponible(archivo):
                            contenidos['entregas/' + Path(archivo).name] = Path(archivo).read_bytes()
            if sum(map(len, contenidos.values())) > self.LIMITE:
                raise ValueError('El respaldo supera el límite de 250 MB.')
            manifiesto = {'version': 1, 'fecha': datetime.now().isoformat(),
                          'sha256': {n: sha256(b).hexdigest() for n, b in contenidos.items()}}
            with ZipFile(salida, 'w', ZIP_DEFLATED) as zip_:
                zip_.writestr('manifiesto.json', json.dumps(manifiesto))
                for nombre, contenido in contenidos.items():
                    zip_.writestr(nombre, contenido)
        return salida.getvalue()

    def restaurar(self, contenido, revision):
        if len(contenido) > self.LIMITE:
            raise ValueError('El respaldo supera el límite de 250 MB.')
        try:
            with TemporaryDirectory(dir=self.ruta.parent) as temporal:
                carpeta = Path(temporal)
                with ZipFile(BytesIO(contenido)) as zip_:
                    nombres = zip_.namelist()
                    if len(nombres) != len(set(nombres)) or sum(i.file_size for i in zip_.infolist()) > self.LIMITE:
                        raise ValueError('Respaldo duplicado o demasiado grande.')
                    for nombre in nombres:
                        partes = PurePosixPath(nombre).parts
                        valido = nombre in ('aula.db', 'manifiesto.json') or (
                            len(partes) == 2 and partes[0] == 'entregas' and partes[1] not in ('.', '..'))
                        if not valido or '\\' in nombre or ':' in nombre:
                            raise ValueError('El respaldo contiene una ruta no permitida.')
                    manifiesto = json.loads(zip_.read('manifiesto.json'))
                    if manifiesto.get('version') != 1 or set(manifiesto['sha256']) != set(nombres) - {'manifiesto.json'}:
                        raise ValueError('El manifiesto del respaldo no es válido.')
                    for nombre, huella in manifiesto['sha256'].items():
                        datos = zip_.read(nombre)
                        if sha256(datos).hexdigest() != huella:
                            raise ValueError('La integridad del respaldo no coincide.')
                        destino = carpeta / nombre
                        destino.parent.mkdir(parents=True, exist_ok=True)
                        destino.write_bytes(datos)
                candidata = carpeta / 'aula.db'
                with conexion(candidata) as db:
                    db.execute('PRAGMA trusted_schema=OFF')
                    if db.execute("SELECT count(*) FROM sqlite_master WHERE type IN ('trigger','view')").fetchone()[0]:
                        raise ValueError('La base contiene estructuras no permitidas.')
                    if db.execute('PRAGMA integrity_check').fetchone()[0] != 'ok' or db.execute('PRAGMA foreign_key_check').fetchall():
                        raise ValueError('La base de datos tiene errores de integridad.')
                sistema = RepositorioSistema(candidata).cargar()
                if sistema is None or not sistema._administrador.activo:
                    raise ValueError('El respaldo no contiene una administración activa.')
                actuales = RepositorioSistema(self.ruta).cargar()
                if actuales._revision != revision:
                    from ..persistencia.repositorios import ConflictoRevision
                    raise ConflictoRevision('Los datos cambiaron. Actualiza antes de restaurar.')
                seguridad = self.ruta.parent / 'respaldos'
                seguridad.mkdir(exist_ok=True)
                anterior = seguridad / f"antes-restauracion-{datetime.now():%Y%m%d-%H%M%S}-{uuid4().hex[:8]}.zip"
                anterior.write_bytes(self.crear())
                # Nombres nuevos: ningún archivo actual se sobrescribe. Si falla, se retiran las copias nuevas.
                nuevos = []
                try:
                    with conexion(candidata) as db:
                        for pk, referencia in db.execute('SELECT pk,archivo FROM entregas').fetchall():
                            origen = carpeta / 'entregas' / Path(referencia.replace('\\', '/')).name
                            if origen.is_file():
                                destino = self.archivos.carpeta / (uuid4().hex + '_' + origen.name.split('_', 1)[-1])
                                shutil.copyfile(origen, destino)
                                nuevos.append(destino)
                                db.execute('UPDATE entregas SET archivo=? WHERE pk=?', (str(destino), pk))
                        db.execute('UPDATE estado SET revision=? WHERE id=1', (actuales._revision + 1,))
                        db.execute('DELETE FROM sesiones_acceso')
                    # La sustitución usa la misma revisión optimista que el resto de operaciones.
                    # BEGIN IMMEDIATE impide perder escrituras de otra instancia de la aplicación.
                    with conexion(self.ruta) as destino:
                        destino.execute('PRAGMA foreign_keys=ON')
                        destino.execute('ATTACH DATABASE ? AS restauracion', (str(candidata),))
                        destino.execute('BEGIN IMMEDIATE')
                        if destino.execute('SELECT revision FROM estado WHERE id=1').fetchone()[0] != revision:
                            from ..persistencia.repositorios import ConflictoRevision
                            raise ConflictoRevision('Los datos cambiaron durante la restauración.')
                        for tabla in RepositorioSistema.TABLAS:
                            destino.execute(f'DELETE FROM main.{tabla}')
                        for tabla in reversed(RepositorioSistema.TABLAS):
                            columnas = ','.join('"' + r[1] + '"' for r in destino.execute(f'PRAGMA main.table_info({tabla})'))
                            destino.execute(f'INSERT INTO main.{tabla} ({columnas}) SELECT {columnas} FROM restauracion.{tabla}')
                        destino.execute('DELETE FROM main.estado')
                        destino.execute('INSERT INTO main.estado SELECT * FROM restauracion.estado')
                        destino.execute('DELETE FROM main.sesiones_acceso')
                except Exception:
                    for archivo in nuevos:
                        archivo.unlink(missing_ok=True)
                    raise
                return anterior.name
        except (BadZipFile, KeyError, TypeError, AttributeError, json.JSONDecodeError, sqlite3.Error, UnicodeError, RuntimeError) as error:
            raise ValueError('El archivo no es un respaldo válido de Aula.') from error
