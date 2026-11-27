"""Clase abstracta base para todas las entidades del sistema."""

# ABC: clase base que permite crear clases abstractas (no se pueden instanciar).
# abstractmethod: decorador que obliga a las subclases a implementar un método.
from abc import ABC, abstractmethod
# datetime: se usa para guardar la fecha y hora en que se crea cada entidad.
from datetime import datetime
# defaultdict: diccionario que crea un valor por defecto cuando la clave no existe.
from collections import defaultdict
# itertools.count: generador de números consecutivos (1, 2, 3, ...).
import itertools


# EntidadBase hereda de ABC, por lo tanto es ABSTRACTA: sirve de "molde"
# común para Cliente, Servicio y Reserva (principio de ABSTRACCIÓN y HERENCIA).
class EntidadBase(ABC):
    """Entidad general del sistema: tiene un identificador único y fecha de creación."""

    # Atributo de CLASE (compartido por todas las instancias): un contador
    # independiente por cada prefijo ("CLI", "SRV", "RES"). Así los clientes
    # se numeran CLI-0001, CLI-0002... y los servicios SRV-0001, SRV-0002...
    _contadores = defaultdict(lambda: itertools.count(1))  # uno por prefijo

    # Constructor: recibe el prefijo que identifica el tipo de entidad.
    def __init__(self, prefijo):
        # Se arma el id con el prefijo y el siguiente número del contador,
        # con 4 dígitos rellenos con ceros (ej. "CLI-0001").
        # El doble guion bajo (__id) hace el atributo PRIVADO (encapsulación).
        self.__id = f"{prefijo}-{next(EntidadBase._contadores[prefijo]):04d}"
        # Se guarda la fecha y hora exactas de creación del objeto.
        self.__fecha_creacion = datetime.now()

    # @property permite leer el id como si fuera un atributo (entidad.id),
    # pero sin poder modificarlo desde fuera (solo lectura).
    @property
    def id(self):
        # Devuelve el identificador privado.
        return self.__id

    # Propiedad de solo lectura para la fecha de creación.
    @property
    def fecha_creacion(self):
        # Devuelve la fecha privada.
        return self.__fecha_creacion

    # Método abstracto: cada subclase DEBE escribir su propia versión
    # (POLIMORFISMO: cada entidad se describe de forma distinta).
    @abstractmethod
    def describir(self):
        """Devuelve una descripción legible de la entidad."""

    # Método abstracto: cada subclase define cómo se valida a sí misma.
    @abstractmethod
    def validar(self):
        """Valida el estado interno de la entidad; lanza excepción si es inválido."""

    # __str__ se ejecuta al hacer print(objeto) o str(objeto).
    def __str__(self):
        # Reutiliza describir(), que cada subclase implementa a su manera.
        return self.describir()
