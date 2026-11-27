"""Clase Reserva: integra cliente, servicio, duración y estado."""

from .entidad import EntidadBase
from .cliente import Cliente
from .servicios import Servicio
from .excepciones import (
    OperacionNoPermitidaError,
    ReservaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)


class Reserva(EntidadBase):
    """Reserva de un servicio por parte de un cliente.

    Estados: PENDIENTE -> CONFIRMADA -> PROCESADA, o CANCELADA.
    """

    PENDIENTE = "PENDIENTE"
    CONFIRMADA = "CONFIRMADA"
    CANCELADA = "CANCELADA"
    PROCESADA = "PROCESADA"

    def __init__(self, cliente, servicio, horas):
        super().__init__("RES")
        if not isinstance(cliente, Cliente):
            raise ReservaError("La reserva necesita un cliente válido")
        if not isinstance(servicio, Servicio):
            raise ReservaError("La reserva necesita un servicio válido")
        if not servicio.disponible:
            raise ServicioNoDisponibleError(servicio.nombre)
        try:
            servicio.validar_parametros(horas)
        except SoftwareFJError as error:
            raise ReservaError(f"Duración de {horas} h no válida para {servicio.nombre}") from error
        self.__cliente = cliente
        self.__servicio = servicio
        self.__horas = horas
        self.__estado = self.PENDIENTE
        self.__total = None

    @property
    def cliente(self):
        return self.__cliente

    @property
    def servicio(self):
        return self.__servicio

    @property
    def horas(self):
        return self.__horas

    @property
    def estado(self):
        return self.__estado

    @property
    def total(self):
        return self.__total

    def validar(self):
        return self.cliente.validar() and self.servicio.validar()

    def confirmar(self):
        if self.__estado != self.PENDIENTE:
            raise OperacionNoPermitidaError(
                f"No se puede confirmar la reserva {self.id} en estado {self.__estado}"
            )
        if not self.servicio.disponible:
            raise ServicioNoDisponibleError(self.servicio.nombre)
        self.__estado = self.CONFIRMADA
        self.servicio.marcar_disponible(False)  # queda ocupado

    def cancelar(self):
        if self.__estado in (self.CANCELADA, self.PROCESADA):
            raise OperacionNoPermitidaError(
                f"No se puede cancelar la reserva {self.id} en estado {self.__estado}"
            )
        if self.__estado == self.CONFIRMADA:
            self.servicio.marcar_disponible(True)
        self.__estado = self.CANCELADA

    def procesar(self, *args, **kwargs):
        """Calcula el total (acepta las variantes de ``Servicio.calcular_costo``)
        y deja la reserva como PROCESADA."""
        if self.__estado != self.CONFIRMADA:
            raise OperacionNoPermitidaError(
                f"Solo se procesan reservas confirmadas ({self.id} está {self.__estado})"
            )
        try:
            total = self.servicio.calcular_costo(self.horas, *args, **kwargs)
        except SoftwareFJError as error:
            raise ReservaError(f"No se pudo procesar la reserva {self.id}") from error
        else:
            self.__total = total
            self.__estado = self.PROCESADA
            return total
        finally:
            # Pase lo que pase, el recurso se libera al terminar el procesamiento
            if self.__estado == self.PROCESADA:
                self.servicio.marcar_disponible(True)

    def describir(self):
        total = f", total ${self.total:,.2f}" if self.total is not None else ""
        return (f"Reserva {self.id} [{self.estado}] {self.cliente.nombre} -> "
                f"{self.servicio.nombre} por {self.horas} h{total}")
