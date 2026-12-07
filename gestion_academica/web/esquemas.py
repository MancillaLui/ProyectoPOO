"""Contratos de entrada de la API, con validación antes de ejecutar casos de uso."""
from datetime import date
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat, field_validator

Texto = Annotated[str, Field(min_length=1)]


# POO: herencia de Pydantic para compartir validación y campos entre contratos.
class Operacion(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    revision: int = Field(ge=0)
    unidad_id: str | None = None
    sesion_id: str | None = None
    examen_id: str | None = None


class Persona(Operacion):
    codigo: Texto
    nombre: Texto
    apellido: Texto
    correo: Texto
    contrasenia: Texto

    @field_validator("correo")
    @classmethod
    def correo_valido(cls, valor):
        if valor.count("@") != 1 or not all(valor.split("@")):
            raise ValueError("Ingresa un correo válido.")
        return valor


# POO: hereda los campos de Persona y añade la especialidad; no es la entidad Docente.
class DocenteNuevo(Persona):
    especialidad: Texto


class EstudianteNuevo(Persona):
    curso: Texto
    seccion: Texto


class CursoNuevo(Operacion):
    codigo: Texto
    nombre: Texto
    grado: Texto
    unidad: Texto
    tema: Texto
    docente: Texto


class MatriculaNueva(Operacion):
    curso: Texto
    estudiante: Texto


class AsistenciaNueva(MatriculaNueva):
    estado: Literal["PRESENTE", "AUSENTE", "TARDANZA"]


class TareaNueva(Operacion):
    curso: Texto
    titulo: Texto
    descripcion: Texto
    fecha_limite: date


class Calificacion(Operacion):
    curso: Texto
    tarea: Texto
    entrega: Texto
    nota: FiniteFloat = Field(ge=0, le=20)
    observaciones: str = ""


class RespuestasNuevas(MatriculaNueva):
    respuestas: list[Texto]


class RevisionNueva(Operacion):
    curso: Texto
    rendicion: Texto
    puntaje: FiniteFloat | None = Field(default=None, ge=0)
    puntajes: dict[str, FiniteFloat] | None = None


class Acceso(BaseModel):
    codigo: Texto
    contrasenia: str


class UsuarioEditado(Operacion):
    nombre: Texto
    apellido: Texto
    correo: Texto
    detalle: Texto


class CursoEditado(Operacion):
    nombre: Texto
    docente: Texto


class Activacion(Operacion):
    activo: bool


class UnidadNueva(Operacion):
    curso: Texto
    titulo: Texto


class SesionNueva(Operacion):
    curso: Texto
    tema: Texto
    fecha: date


class PreguntaNueva(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    tipo: Literal["corta", "verdadero_falso", "multiple", "abierta"]
    enunciado: Texto
    puntaje: FiniteFloat = Field(gt=0, le=100)
    correcta: str = ""
    opciones: list[Texto] = Field(default_factory=list, max_length=20)
    criterio: str = ""


class ExamenNuevo(Operacion):
    curso: Texto
    titulo: Texto
    duracion: int = Field(gt=0, le=600)
    preguntas: list[PreguntaNueva] = Field(min_length=1, max_length=100)
