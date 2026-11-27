"""Servicio abstracto y servicios especializados de Software FJ."""

from abc import abstractmethod

from .entidad import EntidadBase
from .excepciones import (
    CalculoInconsistenteError,
    ParametroFaltanteError,
    ServicioError,
    ValidacionError,
)

IVA = 0.19


class Servicio(EntidadBase):
    """Servicio genérico. Cada subclase define su tarifa y sus reglas."""

    def __init__(self, nombre, tarifa_hora):
        super().__init__("SRV")
        if not nombre:
            raise ParametroFaltanteError("nombre del servicio")
        try:
            tarifa = float(tarifa_hora)
        except (TypeError, ValueError) as error:
            # Encadenamiento: se conserva la causa original
            raise ServicioError(f"Tarifa no numérica para '{nombre}': {tarifa_hora!r}") from error
        if tarifa <= 0:
            raise ServicioError(f"La tarifa de '{nombre}' debe ser positiva")
        self._nombre = nombre
        self._tarifa_hora = tarifa
        self._disponible = True

    @property
    def nombre(self):
        return self._nombre

    @property
    def tarifa_hora(self):
        return self._tarifa_hora

    @property
    def disponible(self):
        return self._disponible

    def marcar_disponible(self, valor):
        self._disponible = bool(valor)

    # --- Métodos que cada servicio sobrescribe ---------------------------
    @abstractmethod
    def costo_base(self, horas):
        """Costo sin impuestos ni descuentos para la duración dada."""

    @abstractmethod
    def validar_parametros(self, horas):
        """Valida la duración y reglas propias del servicio."""

    def validar(self):
        return self.tarifa_hora > 0

    # --- Método "sobrecargado" ------------------------------------------
    def calcular_costo(self, horas, *args, impuesto=None, descuento=0.0):
        """Calcula el costo del servicio. Admite varias formas de llamada:

        * ``calcular_costo(horas)`` -> costo base.
        * ``calcular_costo(horas, True)`` -> costo base + IVA (19 %).
        * ``calcular_costo(horas, impuesto=0.08)`` -> con un impuesto propio.
        * ``calcular_costo(horas, True, 0.10)`` -> con IVA y 10 % de descuento.
        * ``calcular_costo(horas, descuento=0.15)`` -> solo descuento.
        """
        if horas is None:
            raise ParametroFaltanteError("horas")
        if len(args) > 2:
            raise ValidacionError("calcular_costo admite máximo 2 argumentos posicionales extra")
        if len(args) >= 1 and impuesto is None:
            impuesto = IVA if args[0] is True else (args[0] or 0.0)
        if len(args) == 2:
            descuento = args[1]
        impuesto = impuesto or 0.0

        if not 0 <= descuento < 1:
            raise CalculoInconsistenteError(f"Descuento fuera de rango: {descuento}")
        if not 0 <= impuesto < 1:
            raise CalculoInconsistenteError(f"Impuesto fuera de rango: {impuesto}")

        self.validar_parametros(horas)
        base = self.costo_base(horas)
        total = base * (1 - descuento) * (1 + impuesto)
        if total <= 0:
            raise CalculoInconsistenteError(f"Costo calculado inválido: {total}")
        return round(total, 2)

    def _validar_horas(self, horas, minimo, maximo):
        if not isinstance(horas, (int, float)) or isinstance(horas, bool):
            raise ValidacionError(f"La duración debe ser numérica, se recibió {horas!r}")
        if not minimo <= horas <= maximo:
            raise ValidacionError(
                f"Duración de {horas} h fuera del rango permitido para "
                f"{self.nombre} ({minimo}-{maximo} h)"
            )


class ReservaSala(Servicio):
    """Reserva de salas de reuniones según su capacidad."""

    def __init__(self, nombre, tarifa_hora, capacidad):
        super().__init__(nombre, tarifa_hora)
        if not isinstance(capacidad, int) or capacidad <= 0:
            raise ServicioError(f"Capacidad inválida para la sala '{nombre}': {capacidad!r}")
        self.capacidad = capacidad

    def validar_parametros(self, horas):
        self._validar_horas(horas, 1, 12)

    def costo_base(self, horas):
        recargo = 1.2 if self.capacidad > 20 else 1.0  # salas grandes cuestan más
        return self.tarifa_hora * horas * recargo

    def describir(self):
        return (f"Sala '{self.nombre}' para {self.capacidad} personas - "
                f"${self.tarifa_hora:,.0f}/h")


class AlquilerEquipo(Servicio):
    """Alquiler de equipos (portátiles, proyectores, etc.)."""

    def __init__(self, nombre, tarifa_hora, cantidad, deposito=0.0):
        super().__init__(nombre, tarifa_hora)
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ServicioError(f"Cantidad de equipos inválida: {cantidad!r}")
        if deposito < 0:
            raise ServicioError("El depósito no puede ser negativo")
        self.cantidad = cantidad
        self.deposito = deposito

    def validar_parametros(self, horas):
        self._validar_horas(horas, 1, 72)

    def costo_base(self, horas):
        return self.tarifa_hora * horas * self.cantidad + self.deposito

    def describir(self):
        return (f"Alquiler de {self.cantidad} x '{self.nombre}' - "
                f"${self.tarifa_hora:,.0f}/h, depósito ${self.deposito:,.0f}")


class Asesoria(Servicio):
    """Asesoría especializada con un consultor según su nivel."""

    NIVELES = {"junior": 1.0, "senior": 1.5, "experto": 2.0}

    def __init__(self, nombre, tarifa_hora, area, nivel="junior"):
        super().__init__(nombre, tarifa_hora)
        if not area:
            raise ParametroFaltanteError("área de la asesoría")
        if nivel not in self.NIVELES:
            raise ServicioError(
                f"Nivel '{nivel}' no válido. Opciones: {', '.join(self.NIVELES)}"
            )
        self.area = area
        self.nivel = nivel

    def validar_parametros(self, horas):
        self._validar_horas(horas, 0.5, 8)

    def costo_base(self, horas):
        return self.tarifa_hora * horas * self.NIVELES[self.nivel]

    def describir(self):
        return (f"Asesoría '{self.nombre}' en {self.area} (nivel {self.nivel}) - "
                f"${self.tarifa_hora:,.0f}/h")
