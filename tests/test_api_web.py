"""Recorridos HTTP sobre una base temporal y los mismos modelos de POO."""
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from gestion_academica.persistencia.repositorios import RepositorioSistema, ConflictoRevision
from gestion_academica.servicios.sistema_academico import SistemaAcademico
from gestion_academica.web.api import crear_app


class ApiWebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.carpeta = TemporaryDirectory()
        cls.plantilla = Path(cls.carpeta.name) / "plantilla.db"
        RepositorioSistema(cls.plantilla).guardar(SistemaAcademico.con_datos_ejemplo())

    @classmethod
    def tearDownClass(cls):
        cls.carpeta.cleanup()

    def setUp(self):
        self.temporal = TemporaryDirectory()
        self.addCleanup(self.temporal.cleanup)
        self.raiz = Path(self.temporal.name)
        self.ruta = self.raiz / "aula.db"
        copyfile(self.plantilla, self.ruta)
        frontend = self.raiz / "frontend"
        frontend.mkdir()
        (frontend / "index.html").write_text("<title>Aula web</title>", encoding="utf-8")
        self.app = crear_app(self.ruta, frontend)
        self.cliente = self.enterContext(TestClient(self.app, base_url="http://127.0.0.1:8000"))

        self.cliente.post("/api/acceso", json={"codigo":"ADM01", "contrasenia":"admin123"})

    def estado(self):
        respuesta = self.cliente.get("/api/estado")
        self.assertEqual(respuesta.status_code, 200)
        return respuesta.json()

    def enviar(self, ruta, datos, metodo="post"):
        return getattr(self.cliente, metodo)(ruta, json={"revision": self.estado()["revision"], **datos})

    def test_presentacion_publica_y_frontend(self):
        respuesta = self.cliente.get("/api/estado")
        for secreto in ("pbkdf2", "admin123", "credencial", "respuesta_correcta"):
            self.assertNotIn(secreto, respuesta.text)
        self.assertEqual(self.cliente.get("/").status_code, 200)
        self.assertIn("Aula web", self.cliente.get("/").text)
        self.assertEqual(self.cliente.get("/api/salud").json()["estado"], "disponible")

    def test_registro_docente_curso_estudiante_y_matricula(self):
        docente = self.enviar("/api/docentes", {"codigo": "DOC02", "nombre": "Carmen", "apellido": "Paz",
            "correo": "carmen@example.com", "contrasenia": "clave", "especialidad": "Arte"})
        self.assertEqual(docente.status_code, 200)
        curso = self.enviar("/api/cursos", {"codigo": "ART1", "nombre": "Arte", "grado": "3ro", "unidad": "Color", "tema": "Pintura", "docente": "DOC02"})
        self.assertEqual(curso.status_code, 200)
        estudiante = self.enviar("/api/estudiantes", {"curso": "ART1", "codigo": "EST02", "nombre": "Lucía", "apellido": "Pérez",
            "correo": "lucia@example.com", "contrasenia": "clave", "seccion": "B"})
        self.assertEqual(estudiante.status_code, 200)
        matricula = self.enviar("/api/matriculas", {"curso": "ART1", "estudiante": "EST01"})
        self.assertEqual(matricula.status_code, 200)
        self.assertEqual(self.enviar("/api/matriculas", {"curso": "ART1", "estudiante": "EST01"}).status_code, 400)
        recuperado = SistemaAcademico.abrir_persistente(self.ruta)
        self.assertEqual(recuperado.curso.docente.codigo_institucional, "DOC02")
        self.assertEqual(len(recuperado.curso.estudiantes), 2)

    def test_asistencia_y_tarea_validaciones(self):
        respuesta = self.enviar("/api/asistencias", {"curso": "MAT3", "estudiante": "EST01", "estado": "TARDANZA"})
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.json()["cursos"][0]["asistencias"][-1]["estado"], "TARDANZA")
        revision = self.estado()["revision"]
        invalida = self.enviar("/api/tareas", {"curso": "MAT3", "titulo": "Prueba", "descripcion": "Resolver", "fecha_limite": "2026-02-30"})
        self.assertEqual(invalida.status_code, 422)
        self.assertEqual(self.estado()["revision"], revision)
        valida = self.enviar("/api/tareas", {"curso": "MAT3", "titulo": "Prueba", "descripcion": "Resolver", "fecha_limite": "2026-12-20"})
        self.assertEqual(valida.status_code, 200)
        self.assertEqual(len(valida.json()["cursos"][0]["tareas"]), 2)

    def test_archivo_subida_descarga_y_calificacion(self):
        contenido = b"Trabajo de ejemplo para la tarea"
        subida = self.cliente.post("/api/entregas", data={"curso": "MAT3", "tarea": "T1", "estudiante": "EST01", "revision": self.estado()["revision"]},
                                    files={"archivo": ("../../ensayo.txt", contenido, "text/plain")})
        self.assertEqual(subida.status_code, 200, subida.text)
        entrega = subida.json()["cursos"][0]["tareas"][0]["entregas"][-1]
        self.assertEqual(entrega["archivo"], "ensayo.txt")
        descarga = self.cliente.get(entrega["descarga"])
        self.assertEqual(descarga.content, contenido)
        self.assertIn("attachment", descarga.headers["content-disposition"])
        datos = {"curso": "MAT3", "tarea": "T1", "entrega": entrega["codigo"], "nota": 19, "observaciones": "Buen trabajo"}
        self.assertEqual(self.enviar("/api/entregas/calificacion", datos, "patch").status_code, 200)
        datos["nota"] = 21
        self.assertEqual(self.enviar("/api/entregas/calificacion", datos, "patch").status_code, 422)
        self.assertEqual(self.estado()["cursos"][0]["tareas"][0]["entregas"][-1]["nota"], 19)

    def test_conflicto_de_revision_y_limpieza_archivo(self):
        revision = self.estado()["revision"]
        self.enviar("/api/asistencias", {"curso": "MAT3", "estudiante": "EST01", "estado": "PRESENTE"})
        respuesta = self.cliente.post("/api/entregas", data={"curso": "MAT3", "tarea": "T1", "estudiante": "EST01", "revision": revision},
                                      files={"archivo": ("trabajo.txt", b"Contenido", "text/plain")})
        self.assertEqual(respuesta.status_code, 409)
        self.assertEqual(list((self.raiz / "entregas").iterdir()), [])

    def test_responder_y_revisar_examen(self):
        respuesta = self.enviar("/api/examenes/respuestas", {"curso": "MAT3", "estudiante": "EST01", "respuestas": ["verdadero", "class", "Una clase hereda de otra."]})
        self.assertEqual(respuesta.status_code, 200)
        intento = respuesta.json()["cursos"][0]["examen"]["rendiciones"][-1]
        revision = self.enviar("/api/examenes/revision", {"curso": "MAT3", "rendicion": intento["codigo"], "puntaje": 8}, "patch")
        self.assertEqual(revision.status_code, 200)
        recuperado = SistemaAcademico.abrir_persistente(self.ruta)
        self.assertEqual(recuperado.sesion.examenes[0].rendiciones[-1].nota_final, 18)
        self.assertTrue(recuperado.esta_revisada(recuperado.sesion.examenes[0].rendiciones[-1]))

    def test_origen_externo_y_archivo_de_ejemplo(self):
        respuesta = self.cliente.post("/api/asistencias", headers={"Origin": "https://otro.example"}, json={
            "revision": self.estado()["revision"], "curso": "MAT3", "estudiante": "EST01", "estado": "PRESENTE"})
        self.assertEqual(respuesta.status_code, 403)
        self.assertEqual(self.cliente.get("/api/archivos", params={"curso": "MAT3", "tarea": "T1", "entrega": "EN-1"}).status_code, 404)

    def test_conflicto_durante_guardado_devuelve_409(self):
        revision = self.estado()["revision"]
        with patch.object(RepositorioSistema, "guardar", side_effect=ConflictoRevision("Datos actualizados en otra ventana.")):
            respuesta = self.enviar("/api/tareas", {
                "curso": "MAT3", "titulo": "Conflicto", "descripcion": "Prueba", "fecha_limite": "2026-12-20",
            })
        self.assertEqual(respuesta.status_code, 409)
        self.assertEqual(self.estado()["revision"], revision)
        self.assertEqual(len(self.estado()["cursos"][0]["tareas"]), 1)
