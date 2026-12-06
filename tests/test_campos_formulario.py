"""Regresiones de las entradas tipadas compartidas por los formularios."""
import unittest

from gestion_academica.interfaz.componentes import CampoFormulario


class CampoFormularioTests(unittest.TestCase):
    def test_numero_rechaza_texto_no_finitos_y_fuera_de_rango(self):
        campo = CampoFormulario("Nota", tipo="numero", maximo=10)
        for valor in ("texto", "nan", "inf", "-1", "11"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                campo.validar(valor)
        campo.validar("8.5")
        campo.validar("0")
        campo.validar("10")

    def test_fecha_valida_y_fecha_imposible(self):
        campo = CampoFormulario("Fecha", tipo="fecha")
        campo.validar("2026-12-20")
        for valor in ("2026-02-30", "mañana"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                campo.validar(valor)

    def test_seleccion_obligatoria_y_opciones(self):
        campo = CampoFormulario("Asistencia", opciones=("PRESENTE", "AUSENTE"))
        for valor in ("", "OTRO"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                campo.validar(valor)
        campo.validar("PRESENTE")

    def test_correo_y_observaciones_opcionales(self):
        campo = CampoFormulario("Correo", tipo="correo")
        for valor in ("incorrecto", "@dominio", "usuario@"):
            with self.subTest(valor=valor), self.assertRaises(ValueError):
                campo.validar(valor)
        campo.validar("ana@example.com")
        CampoFormulario("Observaciones", obligatorio=False).validar("")
