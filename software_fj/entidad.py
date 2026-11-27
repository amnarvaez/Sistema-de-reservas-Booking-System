"""Clase abstracta base para todas las entidades del sistema."""

from abc import ABC, abstractmethod
from datetime import datetime
from collections import defaultdict
import itertools


class EntidadBase(ABC):
    """Entidad general del sistema: tiene un identificador único y fecha de creación."""

    _contadores = defaultdict(lambda: itertools.count(1))  # uno por prefijo

    def __init__(self, prefijo):
        self.__id = f"{prefijo}-{next(EntidadBase._contadores[prefijo]):04d}"
        self.__fecha_creacion = datetime.now()

    @property
    def id(self):
        return self.__id

    @property
    def fecha_creacion(self):
        return self.__fecha_creacion

    @abstractmethod
    def describir(self):
        """Devuelve una descripción legible de la entidad."""

    @abstractmethod
    def validar(self):
        """Valida el estado interno de la entidad; lanza excepción si es inválido."""

    def __str__(self):
        return self.describir()
