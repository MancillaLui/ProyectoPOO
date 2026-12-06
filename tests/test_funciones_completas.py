"""Permisos, planificación, informes y recuperación sobre bases temporales."""
from io import BytesIO
import json
from zipfile import ZipFile, ZIP_DEFLATED
import unittest

import test_api_web as apoyo
from gestion_academica.servicios.sistema_academico import SistemaAcademico


class FuncionesCompletasTests(unittest.TestCase):
    setUpClass = classmethod(apoyo.ApiWebTests.setUpClass.__func__)
    tearDownClass = classmethod(apoyo.ApiWebTests.tearDownClass.__func__)
    setUp = apoyo.ApiWebTests.setUp
    estado = apoyo.ApiWebTests.estado
    enviar = apoyo.ApiWebTests.enviar

    def entrar(self, codigo='ADM01', clave='admin123'):
        respuesta = self.cliente.post('/api/acceso', json={'codigo': codigo, 'contrasenia': clave})
        self.assertEqual(respuesta.status_code, 200, respuesta.text)
        return respuesta.json()

    def test_autenticacion_cookie_y_revocacion(self):
        self.cliente.post('/api/salir')
        self.assertEqual(self.cliente.get('/api/estado').status_code, 401)
        self.assertEqual(self.cliente.post('/api/acceso', json={'codigo':'ADM01','contrasenia':'incorrecta'}).status_code, 401)
        self.entrar()
        self.assertIn('HttpOnly', self.cliente.post('/api/acceso', json={'codigo':'ADM01','contrasenia':'admin123'}).headers['set-cookie'])
        self.cliente.post('/api/salir')
        self.assertEqual(self.cliente.get('/api/reportes').status_code, 401)

    def test_docente_limitado_a_sus_cursos(self):
        self.enviar('/api/docentes', {'codigo':'DOC02','nombre':'Otro','apellido':'Docente','correo':'otro@example.com','contrasenia':'otra','especialidad':'Arte'})
        self.enviar('/api/cursos', {'codigo':'ART1','nombre':'Arte','grado':'3ro','unidad':'Arte','tema':'Color','docente':'DOC02'})
        datos = self.entrar('DOC01','doc123')
        self.assertEqual([c['codigo'] for c in datos['cursos']], ['MAT3'])
        self.assertEqual(self.enviar('/api/tareas', {'curso':'ART1','titulo':'No autorizado','descripcion':'No','fecha_limite':'2026-12-20'}).status_code, 403)
        self.assertEqual(self.enviar('/api/tareas', {'curso':'MAT3','titulo':'Permitido','descripcion':'Sí','fecha_limite':'2026-12-20'}).status_code, 200)
        self.assertEqual(self.cliente.get('/api/respaldos').status_code, 403)
        self.assertEqual(self.cliente.get('/api/reportes?curso=ART1').status_code, 403)

    def test_estudiante_ve_solo_su_historial_y_no_califica(self):
        self.enviar('/api/estudiantes', {'codigo':'EST02','nombre':'Otro','apellido':'Alumno','correo':'otro@example.com','contrasenia':'otra','seccion':'B','curso':'MAT3'})
        self.enviar('/api/examenes/respuestas', {'curso':'MAT3','estudiante':'EST02','respuestas':['verdadero','class','Herencia']})
        subida = self.cliente.post('/api/entregas', data={'curso':'MAT3','tarea':'T1','estudiante':'EST02','revision':self.estado()['revision']}, files={'archivo':('otro.txt',b'privado','text/plain')})
        descarga = subida.json()['cursos'][0]['tareas'][0]['entregas'][-1]['descarga']
        datos = self.entrar('EST01','est123')
        self.assertEqual([e['codigo'] for e in datos['estudiantes']], ['EST01'])
        self.assertEqual(datos['cursos'][0]['examen']['rendiciones'], [])
        self.assertEqual(len(datos['cursos'][0]['tareas'][0]['entregas']), 1)
        self.assertEqual(self.cliente.get(descarga).status_code, 403)
        self.assertEqual(self.enviar('/api/examenes/respuestas', {'curso':'MAT3','estudiante':'EST02','respuestas':['verdadero','class','Herencia']}).status_code,403)
        self.assertEqual(self.enviar('/api/entregas/calificacion', {'curso':'MAT3','tarea':'T1','entrega':'EN-1','nota':20}, 'patch').status_code,403)
        reporte = self.cliente.get('/api/reportes').json()
        self.assertEqual([r[1] for r in reporte['filas']], ['EST01'])

    def test_edicion_reasignacion_y_desactivacion_conservan_historial(self):
        self.assertEqual(self.enviar('/api/usuarios/EST01', {'nombre':'Ana María','apellido':'Flores','correo':'ana@example.com','detalle':'C'}, 'patch').status_code,200)
        self.enviar('/api/docentes', {'codigo':'DOC02','nombre':'Otra','apellido':'Profesora','correo':'otra@example.com','contrasenia':'otra','especialidad':'Matemática'})
        self.assertEqual(self.enviar('/api/cursos/MAT3', {'nombre':'Matemática avanzada','docente':'DOC02'}, 'patch').status_code,200)
        s = SistemaAcademico.abrir_persistente(self.ruta)
        self.assertEqual(s.docentes[0].cursos, [])
        self.assertIs(s.curso.docente, s.docentes[1])
        self.assertEqual(self.enviar('/api/activacion/usuario/EST01', {'activo':False}, 'patch').status_code,200)
        self.assertEqual(self.cliente.post('/api/acceso', json={'codigo':'EST01','contrasenia':'est123'}).status_code,401)
        self.assertEqual(len(SistemaAcademico.abrir_persistente(self.ruta).sesion.tareas[0].entregas),1)
        self.assertEqual(self.enviar('/api/activacion/usuario/ADM01', {'activo':False}, 'patch').status_code,400)
        self.assertEqual(self.enviar('/api/activacion/curso/MAT3', {'activo':False}, 'patch').status_code,200)
        self.assertEqual(self.enviar('/api/activacion/curso/MAT3', {'activo':True}, 'patch').status_code,200)

    def test_varias_sesiones_examenes_y_revision_de_todas_las_abiertas(self):
        self.assertEqual(self.enviar('/api/unidades', {'curso':'MAT3','titulo':'Segunda unidad'}).status_code,200)
        self.assertEqual(self.enviar('/api/sesiones', {'curso':'MAT3','unidad_id':'U2','tema':'Herencia','fecha':'2026-12-06'}).status_code,200)
        contexto = {'curso':'MAT3','unidad_id':'U2','sesion_id':'S1'}
        preguntas = [dict(tipo='multiple',enunciado='¿Palabra clave?',puntaje=4,opciones=['class','clase'],correcta='class'),
                     dict(tipo='abierta',enunciado='Explica herencia',puntaje=8,criterio='Ejemplo'),
                     dict(tipo='abierta',enunciado='Explica composición',puntaje=8,criterio='Relación')]
        respuesta = self.enviar('/api/examenes',{**contexto,'titulo':'Parcial','duracion':45,'preguntas':preguntas})
        self.assertEqual(respuesta.status_code,200,respuesta.text)
        self.assertEqual(self.enviar('/api/examenes/respuestas',{**contexto,'estudiante':'EST01','respuestas':['class','heredar','contener']}).status_code,200)
        parcial = self.enviar('/api/examenes/revision',{**contexto,'rendicion':'RE-1','puntajes':{'P2':7}},'patch')
        self.assertEqual(parcial.status_code,400)
        revision = self.enviar('/api/examenes/revision',{**contexto,'rendicion':'RE-1','puntajes':{'P2':7,'P3':6}},'patch')
        self.assertEqual(revision.status_code,200,revision.text)
        s=SistemaAcademico.abrir_persistente(self.ruta)
        self.assertEqual(s.curso.unidades[1].sesiones[0].examenes[0].rendiciones[0].nota_final,17)
        self.assertEqual(s.curso.unidades[0].sesiones[0].examenes[0].rendiciones,[])
        invalida=self.enviar('/api/tareas',{**contexto,'sesion_id':'NO','titulo':'No','descripcion':'No','fecha_limite':'2026-12-20'})
        self.assertEqual(invalida.status_code,404)

    def test_reportes_csv_y_pdf(self):
        reporte=self.cliente.get('/api/reportes').json()
        self.assertEqual(reporte['filas'][0][8],18)
        self.assertEqual(reporte['filas'][0][9],1)
        csv=self.cliente.get('/api/reportes?formato=csv')
        self.assertIn('Ana Flores',csv.content.decode('utf-8-sig'))
        pdf=self.cliente.get('/api/reportes?formato=pdf')
        self.assertEqual(pdf.status_code,200,pdf.text[:100] if pdf.status_code!=200 else '')
        self.assertTrue(pdf.content.startswith(b'%PDF'))

    def test_respaldo_restauracion_y_revocacion_de_sesiones(self):
        contenido=b'Trabajo conservado'
        respuesta=self.cliente.post('/api/entregas',data={'curso':'MAT3','tarea':'T1','estudiante':'EST01','revision':self.estado()['revision']},files={'archivo':('ensayo.txt',contenido,'text/plain')})
        self.assertEqual(respuesta.status_code,200)
        respaldo=self.cliente.get('/api/respaldos')
        self.assertEqual(respaldo.status_code,200)
        with ZipFile(BytesIO(respaldo.content)) as zip_:
            self.assertIn('aula.db',zip_.namelist())
            self.assertEqual(len([n for n in zip_.namelist() if n.startswith('entregas/')]),1)
        self.enviar('/api/tareas',{'curso':'MAT3','titulo':'Posterior','descripcion':'No estará al restaurar','fecha_limite':'2026-12-20'})
        revision=self.estado()['revision']
        r=self.cliente.post('/api/respaldos/restaurar',data={'revision':revision},files={'archivo':('respaldo.zip',respaldo.content,'application/zip')})
        self.assertEqual(r.status_code,200,r.text)
        self.assertEqual(self.cliente.get('/api/estado').status_code,401)
        self.entrar()
        estado=self.estado()
        self.assertEqual(estado['revision'],revision+1)
        self.assertEqual(len(estado['cursos'][0]['tareas']),1)
        entrega=estado['cursos'][0]['tareas'][0]['entregas'][-1]
        self.assertEqual(self.cliente.get(entrega['descarga']).content,contenido)
        self.assertTrue((self.raiz/'respaldos'/r.json()['copia_anterior']).is_file())

    def test_respaldo_invalido_no_modifica_base(self):
        revision=self.estado()['revision']
        buffer=BytesIO()
        with ZipFile(buffer,'w',ZIP_DEFLATED) as zip_:
            zip_.writestr('../fuera.txt','No permitido')
        for contenido in (b'no es un zip',buffer.getvalue()):
            r=self.cliente.post('/api/respaldos/restaurar',data={'revision':revision},files={'archivo':('invalido.zip',contenido,'application/zip')})
            self.assertEqual(r.status_code,400,r.text)
            self.assertEqual(self.estado()['revision'],revision)
