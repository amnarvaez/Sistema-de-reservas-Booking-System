"""Servicio abstracto y servicios especializados de Software FJ."""

# abstractmethod: obliga a cada servicio concreto a implementar ciertos métodos.
from abc import abstractmethod

# Clase abstracta general de la que hereda Servicio.
from .entidad import EntidadBase
# Excepciones personalizadas que pueden lanzar los servicios.
from .excepciones import (
    CalculoInconsistenteError,
    ParametroFaltanteError,
    ServicioError,
    ValidacionError,
)

# Constante con el IVA de Colombia (19 %), usada en el cálculo de costos.
IVA = 0.19


# Servicio hereda de EntidadBase. Sigue siendo ABSTRACTA porque tiene
# métodos abstractos (costo_base y validar_parametros) sin implementar.
class Servicio(EntidadBase):
    """Servicio genérico. Cada subclase define su tarifa y sus reglas."""

    # Constructor común a todos los servicios: nombre y tarifa por hora.
    def __init__(self, nombre, tarifa_hora):
        # Llama al constructor de EntidadBase con el prefijo "SRV".
        super().__init__("SRV")
        # El nombre es obligatorio.
        if not nombre:
            raise ParametroFaltanteError("nombre del servicio")
        # Se intenta convertir la tarifa a número decimal.
        try:
            tarifa = float(tarifa_hora)
        # Si no se puede (ej. "cincuenta mil"), Python lanza TypeError o ValueError.
        except (TypeError, ValueError) as error:
            # Encadenamiento: se conserva la causa original
            # "raise ... from error" crea un ServicioError propio y guarda el
            # error original de Python en __cause__ (ENCADENAMIENTO DE EXCEPCIONES).
            raise ServicioError(f"Tarifa no numérica para '{nombre}': {tarifa_hora!r}") from error
        # La tarifa debe ser mayor que cero.
        if tarifa <= 0:
            raise ServicioError(f"La tarifa de '{nombre}' debe ser positiva")
        # Atributos "protegidos" (un guion bajo): las subclases pueden usarlos.
        self._nombre = nombre
        # Tarifa ya convertida a número.
        self._tarifa_hora = tarifa
        # Todo servicio nuevo empieza disponible para reservar.
        self._disponible = True

    # Propiedad de solo lectura para el nombre.
    @property
    def nombre(self):
        # Devuelve el nombre del servicio.
        return self._nombre

    # Propiedad de solo lectura para la tarifa por hora.
    @property
    def tarifa_hora(self):
        # Devuelve la tarifa.
        return self._tarifa_hora

    # Propiedad de solo lectura para saber si el servicio está libre.
    @property
    def disponible(self):
        # Devuelve True si está libre, False si está ocupado.
        return self._disponible

    # Cambia la disponibilidad del servicio (lo usa la clase Reserva).
    def marcar_disponible(self, valor):
        # bool() asegura que siempre se guarde True o False.
        self._disponible = bool(valor)

    # --- Métodos que cada servicio sobrescribe ---------------------------
    # Método abstracto: cada tipo de servicio calcula su costo a su manera.
    @abstractmethod
    def costo_base(self, horas):
        """Costo sin impuestos ni descuentos para la duración dada."""

    # Método abstracto: cada tipo de servicio tiene sus propios límites de horas.
    @abstractmethod
    def validar_parametros(self, horas):
        """Valida la duración y reglas propias del servicio."""

    # Implementación del método abstracto validar() de EntidadBase.
    def validar(self):
        # Un servicio es válido si su tarifa es positiva.
        return self.tarifa_hora > 0

    # --- Método "sobrecargado" ------------------------------------------
    # Python no permite varios métodos con el mismo nombre, así que la
    # SOBRECARGA se simula con *args (argumentos posicionales extra) y
    # parámetros opcionales con valor por defecto.
    def calcular_costo(self, horas, *args, impuesto=None, descuento=0.0):
        """Calcula el costo del servicio. Admite varias formas de llamada:

        * ``calcular_costo(horas)`` -> costo base.
        * ``calcular_costo(horas, True)`` -> costo base + IVA (19 %).
        * ``calcular_costo(horas, impuesto=0.08)`` -> con un impuesto propio.
        * ``calcular_costo(horas, True, 0.10)`` -> con IVA y 10 % de descuento.
        * ``calcular_costo(horas, descuento=0.15)`` -> solo descuento.
        """
        # Las horas son obligatorias.
        if horas is None:
            raise ParametroFaltanteError("horas")
        # Se aceptan como máximo 2 argumentos extra (impuesto y descuento).
        if len(args) > 2:
            raise ValidacionError("calcular_costo admite máximo 2 argumentos posicionales extra")
        # Si llegó un primer argumento extra y no se pasó impuesto por nombre:
        if len(args) >= 1 and impuesto is None:
            # True significa "aplicar IVA"; un número es un impuesto propio.
            impuesto = IVA if args[0] is True else (args[0] or 0.0)
        # Si llegó un segundo argumento extra, es el descuento.
        if len(args) == 2:
            descuento = args[1]
        # Si no hay impuesto, se usa 0.
        impuesto = impuesto or 0.0

        # El descuento debe estar entre 0 % y 99,99 %.
        if not 0 <= descuento < 1:
            raise CalculoInconsistenteError(f"Descuento fuera de rango: {descuento}")
        # El impuesto también debe estar entre 0 % y 99,99 %.
        if not 0 <= impuesto < 1:
            raise CalculoInconsistenteError(f"Impuesto fuera de rango: {impuesto}")

        # Revisa que las horas cumplan las reglas del servicio concreto.
        self.validar_parametros(horas)
        # POLIMORFISMO: se llama al costo_base() de la subclase real
        # (sala, equipo o asesoría), sin saber cuál es.
        base = self.costo_base(horas)
        # Aplica primero el descuento y luego el impuesto.
        total = base * (1 - descuento) * (1 + impuesto)
        # Un total cero o negativo indica un cálculo inconsistente.
        if total <= 0:
            raise CalculoInconsistenteError(f"Costo calculado inválido: {total}")
        # Devuelve el total redondeado a 2 decimales.
        return round(total, 2)

    # Método auxiliar (uso interno) para validar la duración en horas.
    def _validar_horas(self, horas, minimo, maximo):
        # Las horas deben ser int o float (bool se excluye porque True cuenta como 1).
        if not isinstance(horas, (int, float)) or isinstance(horas, bool):
            raise ValidacionError(f"La duración debe ser numérica, se recibió {horas!r}")
        # Las horas deben estar dentro del rango permitido por el servicio.
        if not minimo <= horas <= maximo:
            raise ValidacionError(
                f"Duración de {horas} h fuera del rango permitido para "
                f"{self.nombre} ({minimo}-{maximo} h)"
            )


# ----------------------------------------------------------------------
# SERVICIO 1: hereda de Servicio y sobrescribe sus métodos abstractos.
class ReservaSala(Servicio):
    """Reserva de salas de reuniones según su capacidad."""

    # Además de nombre y tarifa, una sala tiene capacidad (personas).
    def __init__(self, nombre, tarifa_hora, capacidad):
        # Reutiliza las validaciones del constructor de Servicio.
        super().__init__(nombre, tarifa_hora)
        # La capacidad debe ser un entero positivo.
        if not isinstance(capacidad, int) or capacidad <= 0:
            raise ServicioError(f"Capacidad inválida para la sala '{nombre}': {capacidad!r}")
        # Guarda la capacidad.
        self.capacidad = capacidad

    # Regla propia: una sala se reserva entre 1 y 12 horas.
    def validar_parametros(self, horas):
        # Usa el método auxiliar heredado de Servicio.
        self._validar_horas(horas, 1, 12)

    # Costo propio: tarifa x horas, con 20 % de recargo si la sala es grande.
    def costo_base(self, horas):
        # Recargo de 1.2 si caben más de 20 personas; si no, 1.0 (sin recargo).
        recargo = 1.2 if self.capacidad > 20 else 1.0  # salas grandes cuestan más
        # Devuelve el costo sin impuestos ni descuentos.
        return self.tarifa_hora * horas * recargo

    # Descripción propia de una sala (polimorfismo).
    def describir(self):
        # Ej.: "Sala 'Sala Andes' para 10 personas - $50,000/h".
        return (f"Sala '{self.nombre}' para {self.capacidad} personas - "
                f"${self.tarifa_hora:,.0f}/h")


# ----------------------------------------------------------------------
# SERVICIO 2: alquiler de equipos.
class AlquilerEquipo(Servicio):
    """Alquiler de equipos (portátiles, proyectores, etc.)."""

    # Además de nombre y tarifa: cantidad de equipos y depósito opcional.
    def __init__(self, nombre, tarifa_hora, cantidad, deposito=0.0):
        # Reutiliza las validaciones del constructor de Servicio.
        super().__init__(nombre, tarifa_hora)
        # La cantidad debe ser un entero positivo.
        if not isinstance(cantidad, int) or cantidad <= 0:
            raise ServicioError(f"Cantidad de equipos inválida: {cantidad!r}")
        # El depósito no puede ser negativo.
        if deposito < 0:
            raise ServicioError("El depósito no puede ser negativo")
        # Guarda la cantidad de equipos.
        self.cantidad = cantidad
        # Guarda el valor del depósito.
        self.deposito = deposito

    # Regla propia: los equipos se alquilan entre 1 y 72 horas.
    def validar_parametros(self, horas):
        # Usa el método auxiliar heredado de Servicio.
        self._validar_horas(horas, 1, 72)

    # Costo propio: tarifa x horas x cantidad de equipos + depósito.
    def costo_base(self, horas):
        # Devuelve el costo sin impuestos ni descuentos.
        return self.tarifa_hora * horas * self.cantidad + self.deposito

    # Descripción propia de un alquiler (polimorfismo).
    def describir(self):
        # Ej.: "Alquiler de 3 x 'Portátil' - $8,000/h, depósito $20,000".
        return (f"Alquiler de {self.cantidad} x '{self.nombre}' - "
                f"${self.tarifa_hora:,.0f}/h, depósito ${self.deposito:,.0f}")


# ----------------------------------------------------------------------
# SERVICIO 3: asesoría especializada.
class Asesoria(Servicio):
    """Asesoría especializada con un consultor según su nivel."""

    # Multiplicador de la tarifa según el nivel del consultor.
    NIVELES = {"junior": 1.0, "senior": 1.5, "experto": 2.0}

    # Además de nombre y tarifa: área de la asesoría y nivel del consultor.
    def __init__(self, nombre, tarifa_hora, area, nivel="junior"):
        # Reutiliza las validaciones del constructor de Servicio.
        super().__init__(nombre, tarifa_hora)
        # El área es obligatoria.
        if not area:
            raise ParametroFaltanteError("área de la asesoría")
        # El nivel debe ser uno de los definidos en NIVELES.
        if nivel not in self.NIVELES:
            raise ServicioError(
                f"Nivel '{nivel}' no válido. Opciones: {', '.join(self.NIVELES)}"
            )
        # Guarda el área.
        self.area = area
        # Guarda el nivel.
        self.nivel = nivel

    # Regla propia: una asesoría dura entre media hora y 8 horas.
    def validar_parametros(self, horas):
        # Usa el método auxiliar heredado de Servicio.
        self._validar_horas(horas, 0.5, 8)

    # Costo propio: tarifa x horas x multiplicador del nivel.
    def costo_base(self, horas):
        # Devuelve el costo sin impuestos ni descuentos.
        return self.tarifa_hora * horas * self.NIVELES[self.nivel]

    # Descripción propia de una asesoría (polimorfismo).
    def describir(self):
        # Ej.: "Asesoría 'Arquitectura Cloud' en Cloud (nivel senior) - $120,000/h".
        return (f"Asesoría '{self.nombre}' en {self.area} (nivel {self.nivel}) - "
                f"${self.tarifa_hora:,.0f}/h")
