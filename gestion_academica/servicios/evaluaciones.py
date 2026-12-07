"""Fábrica que valida contratos y construye preguntas polimórficas."""
from math import isfinite

from ..modelos.preguntas import (
    PreguntaVerdaderoFalso, PreguntaRespuestaCorta, PreguntaOpcionMultiple, PreguntaAbierta,
)


# POO: fábrica simple; construye subtipos de Pregunta a partir de una configuración.
class FabricaPreguntas:
    def crear(self, codigo, datos):
        tipo, texto, puntos = datos['tipo'], datos['enunciado'].strip(), float(datos['puntaje'])
        correcta = datos.get('correcta', '')
        if not texto or not isfinite(puntos) or puntos <= 0:
            raise ValueError('La pregunta necesita un enunciado y un puntaje positivo.')
        argumentos = codigo, texto, puntos
        if tipo == 'abierta':
            return PreguntaAbierta(*argumentos, datos.get('criterio', ''))
        if tipo == 'verdadero_falso':
            if str(correcta).lower() not in ('verdadero', 'falso'):
                raise ValueError('Indica Verdadero o Falso como respuesta correcta.')
            return PreguntaVerdaderoFalso(*argumentos, str(correcta).lower() == 'verdadero')
        if tipo == 'multiple':
            opciones = [o.strip() for o in datos.get('opciones', [])]
            if len(opciones) < 2 or len(set(opciones)) != len(opciones) or not all(opciones) or correcta not in opciones:
                raise ValueError('Agrega al menos dos opciones diferentes e indica la correcta.')
            return PreguntaOpcionMultiple(*argumentos, opciones, correcta)
        if tipo == 'corta' and str(correcta).strip():
            return PreguntaRespuestaCorta(*argumentos, correcta)
        raise ValueError('Selecciona un tipo y una respuesta correcta válidos.')
