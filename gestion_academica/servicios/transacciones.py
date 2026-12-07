"""Restaura el estado de los objetos si una operación persistente falla."""
from copy import deepcopy
from functools import wraps


# POO: conserva identidad y estado del grafo de entidades para poder restaurarlo.
class EstadoObjetos:
    """Captura entidades conservando su identidad para las vistas que las consultan."""

    def __init__(self, sistema):
        self.objetos = []
        vistos = set()

        def recorrer(valor):
            if id(valor) in vistos:
                return
            vistos.add(id(valor))
            if isinstance(valor, dict):
                for elemento in valor.values():
                    recorrer(elemento)
            elif isinstance(valor, (list, tuple, set)):
                for elemento in valor:
                    recorrer(elemento)
            elif valor is sistema or type(valor).__module__.startswith("gestion_academica.modelos"):
                self.objetos.append(valor)
                for nombre, elemento in valor.__dict__.items():
                    if nombre != "_repositorio":
                        recorrer(elemento)

        recorrer(sistema)
        memo = {id(sistema._repositorio): sistema._repositorio}
        self.estados = [(objeto, deepcopy(objeto.__dict__, memo)) for objeto in self.objetos]
        self.inverso = {id(memo[id(objeto)]): objeto for objeto in self.objetos if id(objeto) in memo}
        self.inverso[id(sistema._repositorio)] = sistema._repositorio

    def restaurar(self):
        memo = dict(self.inverso)
        for objeto, estado in self.estados:
            objeto.__dict__.clear()
            objeto.__dict__.update(deepcopy(estado, memo))


# Decorador de funciones: añade persistencia y utiliza el objeto EstadoObjetos.
def operacion_persistente(metodo):
    @wraps(metodo)
    def ejecutar(sistema, *args, **kwargs):
        if sistema._repositorio is None:
            return metodo(sistema, *args, **kwargs)
        estado = EstadoObjetos(sistema)
        try:
            resultado = metodo(sistema, *args, **kwargs)
            sistema._repositorio.guardar(sistema)
            return resultado
        except Exception:
            estado.restaurar()
            raise
    return ejecutar
