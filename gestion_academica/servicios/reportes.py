"""Informes calculados desde las entidades, con exportadores intercambiables."""
import csv
from io import BytesIO, StringIO
from xml.sax.saxutils import escape


# POO: separa el cálculo del informe de sus formatos de salida.
class ReporteAcademico:
    COLUMNAS = ('Curso', 'Código', 'Estudiante', 'Presentes', 'Ausentes', 'Tardanzas',
                'Tareas pendientes', 'Tareas por calificar', 'Promedio tareas /20',
                'Exámenes pendientes', 'Exámenes por revisar', 'Promedio exámenes /20')

    def filas(self, estado, curso=None):
        estudiantes = {e['codigo']: e for e in estado['estudiantes']}
        filas = []
        for c in estado['cursos']:
            if curso and c['codigo'] != curso:
                continue
            sesiones = [s for u in c['detalle_unidades'] for s in u['sesiones']]
            tareas = [t for s in sesiones for t in s['tareas']]
            examenes = [e for s in sesiones for e in s['examenes']]
            for codigo in c['estudiantes']:
                alumno = estudiantes[codigo]
                estados = []
                for sesion in sesiones:
                    registros = [a['estado'] for a in sesion['asistencias'] if a['estudiante'] == codigo]
                    if registros:
                        estados.append(registros[-1])
                notas, pendientes, por_calificar = [], 0, 0
                for tarea in tareas:
                    entregas = [e for e in tarea['entregas'] if e['estudiante'] == codigo]
                    if not entregas:
                        pendientes += 1
                    elif entregas[-1]['estado'] == 'CALIFICADA':
                        notas.append(entregas[-1]['nota'])
                    else:
                        por_calificar += 1
                notas_examen, faltantes, revisar = [], 0, 0
                for examen in examenes:
                    intentos = [r for r in examen['rendiciones'] if r['estudiante'] == codigo]
                    if not intentos:
                        faltantes += 1
                        continue
                    intento = intentos[-1]
                    manual = any(p['tipo'] == 'abierta' for p in examen['preguntas'])
                    if manual and not intento['revisada']:
                        revisar += 1
                    elif examen['maximo']:
                        notas_examen.append(intento['nota'] * 20 / examen['maximo'])
                promedio = lambda n: round(sum(n) / len(n), 2) if n else ''
                filas.append([c['nombre'], codigo, f"{alumno['nombre']} {alumno['apellido']}",
                              estados.count('PRESENTE'), estados.count('AUSENTE'), estados.count('TARDANZA'),
                              pendientes, por_calificar, promedio(notas), faltantes, revisar, promedio(notas_examen)])
        return filas


# POO: contrato por comportamiento; exportar() también existe en ExportadorPDF.
class ExportadorCSV:
    def exportar(self, columnas, filas):
        salida = StringIO(newline='')
        escritor = csv.writer(salida)
        # Evita que nombres o códigos se interpreten como fórmulas al abrir en Excel.
        def celda(valor):
            return "'" + valor if isinstance(valor, str) and valor.lstrip().startswith(('=', '+', '-', '@')) else valor
        escritor.writerow(columnas)
        escritor.writerows([[celda(c) for c in f] for f in filas])
        return salida.getvalue().encode('utf-8-sig')


# POO: implementa el mismo contrato exportar() sin heredar de ExportadorCSV.
class ExportadorPDF:
    def exportar(self, columnas, filas):
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4, landscape
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle
        salida = BytesIO()
        estilos = getSampleStyleSheet()
        celda = ParagraphStyle('celda', fontSize=7, leading=9)
        encabezado = ParagraphStyle('encabezado', parent=celda, textColor=colors.white)
        tabla = [[Paragraph(escape(str(c)), encabezado) for c in columnas]]
        tabla += [[Paragraph(escape(str(c)), celda) for c in f] for f in filas]
        documento = SimpleDocTemplate(salida, pagesize=landscape(A4), rightMargin=24, leftMargin=24,
                                     topMargin=28, bottomMargin=28, title='Aula - Informe académico')
        anchos = [76, 49, 110, 40, 40, 40, 53, 58, 60, 53, 58, 57]
        t = LongTable(tabla, colWidths=anchos, repeatRows=1)
        t.setStyle(TableStyle([('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#142d50')),
                               ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                               ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f1f5f9')]),
                               ('BOTTOMPADDING', (0, 0), (-1, -1), 7)]))
        contenido = [Paragraph('Aula | Informe académico', estilos['Title']),
                     Paragraph('Última entrega e intento por actividad. Los promedios excluyen trabajos pendientes de revisión. '
                               'La ausencia de asistencia no se cuenta como falta. Los exámenes se normalizan a 20 puntos.', estilos['Normal']),
                     Spacer(1, 14), t]
        def pagina(canvas, doc):
            canvas.setFont('Helvetica', 8)
            canvas.drawRightString(815, 14, f'Página {doc.page}')
        documento.build(contenido, onFirstPage=pagina, onLaterPages=pagina)
        return salida.getvalue()
