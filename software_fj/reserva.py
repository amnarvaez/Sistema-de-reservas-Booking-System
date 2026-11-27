"""Clase Reserva: integra cliente, servicio, duración y estado."""

# Clase abstracta general de la que hereda Reserva.
from .entidad import EntidadBase
# Se importan Cliente y Servicio para comprobar los tipos recibidos.
from .cliente import Cliente
from .servicios import Servicio
# Excepciones personalizadas que usa la reserva.
from .excepciones import (
    OperacionNoPermitidaError,
    ReservaError,
    ServicioNoDisponibleError,
    SoftwareFJError,
)


# Reserva hereda de EntidadBase y une a un cliente con un servicio.
class Reserva(EntidadBase):
    """Reserva de un servicio por parte de un cliente.

    Estados: PENDIENTE -> CONFIRMADA -> PROCESADA, o CANCELADA.
    """

    # Constantes con los posibles estados de una reserva.
    PENDIENTE = "PENDIENTE"    # recién creada
    CONFIRMADA = "CONFIRMADA"  # aceptada; el servicio queda ocupado
    CANCELADA = "CANCELADA"    # anulada
    PROCESADA = "PROCESADA"    # cobrada; ya tiene total

    # Constructor: recibe el cliente, el servicio y la duración en horas.
    def __init__(self, cliente, servicio, horas):
        # Llama al constructor de EntidadBase con el prefijo "RES".
        super().__init__("RES")
        # El cliente debe ser realmente un objeto Cliente.
        if not isinstance(cliente, Cliente):
            raise ReservaError("La reserva necesita un cliente válido")
        # El servicio debe ser realmente un objeto Servicio (o subclase).
        if not isinstance(servicio, Servicio):
            raise ReservaError("La reserva necesita un servicio válido")
        # No se puede reservar un servicio que ya está ocupado.
        if not servicio.disponible:
            raise ServicioNoDisponibleError(servicio.nombre)
        # Se validan las horas con las reglas del servicio concreto.
        try:
            servicio.validar_parametros(horas)
        # Si las horas no son válidas, se captura el error original...
        except SoftwareFJError as error:
            # ...y se relanza como ReservaError, conservando la causa (encadenamiento).
            raise ReservaError(f"Duración de {horas} h no válida para {servicio.nombre}") from error
        # Atributos privados (encapsulación): solo se leen con propiedades.
        self.__cliente = cliente
        self.__servicio = servicio
        self.__horas = horas
        # Toda reserva nueva empieza en estado PENDIENTE.
        self.__estado = self.PENDIENTE
        # Aún no hay total: se calcula al procesar.
        self.__total = None

    # Propiedad de solo lectura: cliente de la reserva.
    @property
    def cliente(self):
        return self.__cliente

    # Propiedad de solo lectura: servicio reservado.
    @property
    def servicio(self):
        return self.__servicio

    # Propiedad de solo lectura: duración en horas.
    @property
    def horas(self):
        return self.__horas

    # Propiedad de solo lectura: estado actual.
    @property
    def estado(self):
        return self.__estado

    # Propiedad de solo lectura: total cobrado (None si no se ha procesado).
    @property
    def total(self):
        return self.__total

    # Implementación del método abstracto validar(): la reserva es válida
    # si su cliente y su servicio son válidos.
    def validar(self):
        return self.cliente.validar() and self.servicio.validar()

    # Pasa la reserva de PENDIENTE a CONFIRMADA.
    def confirmar(self):
        # Solo se puede confirmar una reserva PENDIENTE.
        if self.__estado != self.PENDIENTE:
            raise OperacionNoPermitidaError(
                f"No se puede confirmar la reserva {self.id} en estado {self.__estado}"
            )
        # El servicio debe seguir libre en el momento de confirmar.
        if not self.servicio.disponible:
            raise ServicioNoDisponibleError(self.servicio.nombre)
        # Cambia el estado a CONFIRMADA.
        self.__estado = self.CONFIRMADA
        # El servicio queda ocupado para otras reservas.
        self.servicio.marcar_disponible(False)  # queda ocupado

    # Anula la reserva.
    def cancelar(self):
        # No se puede cancelar algo ya cancelado o ya cobrado.
        if self.__estado in (self.CANCELADA, self.PROCESADA):
            raise OperacionNoPermitidaError(
                f"No se puede cancelar la reserva {self.id} en estado {self.__estado}"
            )
        # Si estaba confirmada, se libera el servicio.
        if self.__estado == self.CONFIRMADA:
            self.servicio.marcar_disponible(True)
        # Cambia el estado a CANCELADA.
        self.__estado = self.CANCELADA

    # Calcula el total y cierra la reserva. *args y **kwargs se pasan tal cual
    # a calcular_costo, así se aceptan todas sus variantes (sobrecarga).
    def procesar(self, *args, **kwargs):
        """Calcula el total (acepta las variantes de ``Servicio.calcular_costo``)
        y deja la reserva como PROCESADA."""
        # Solo se procesan reservas CONFIRMADAS.
        if self.__estado != self.CONFIRMADA:
            raise OperacionNoPermitidaError(
                f"Solo se procesan reservas confirmadas ({self.id} está {self.__estado})"
            )
        # try/except/else/finally completo:
        try:
            # Intenta calcular el costo (polimorfismo: depende del tipo de servicio).
            total = self.servicio.calcular_costo(self.horas, *args, **kwargs)
        # Si el cálculo falla, se relanza como ReservaError conservando la causa.
        except SoftwareFJError as error:
            raise ReservaError(f"No se pudo procesar la reserva {self.id}") from error
        # else: solo se ejecuta si el cálculo fue exitoso.
        else:
            # Guarda el total calculado.
            self.__total = total
            # Cambia el estado a PROCESADA.
            self.__estado = self.PROCESADA
            # Devuelve el total a quien llamó el método.
            return total
        # finally: se ejecuta SIEMPRE, haya funcionado o no.
        finally:
            # Pase lo que pase, el recurso se libera al terminar el procesamiento
            # (solo si quedó PROCESADA; si falló, la reserva sigue CONFIRMADA).
            if self.__estado == self.PROCESADA:
                self.servicio.marcar_disponible(True)

    # Implementación del método abstracto describir().
    def describir(self):
        # Si ya hay total, se agrega al texto; si no, se deja vacío.
        total = f", total ${self.total:,.2f}" if self.total is not None else ""
        # Ej.: "Reserva RES-0001 [PROCESADA] Ana Gómez -> Sala Andes por 3 h, total $160,650.00".
        return (f"Reserva {self.id} [{self.estado}] {self.cliente.nombre} -> "
                f"{self.servicio.nombre} por {self.horas} h{total}")
