"""Excepciones personalizadas del sistema Software FJ.

Todas heredan de ``SoftwareFJError`` para poder capturarlas de forma
general cuando sea necesario, o de forma específica cuando se quiera
reaccionar a un error concreto.
"""


class SoftwareFJError(Exception):
    """Excepción base de todo el sistema."""

    def __init__(self, mensaje, codigo="ERR_GENERAL"):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.codigo = codigo

    def __str__(self):
        return f"[{self.codigo}] {self.mensaje}"


class ValidacionError(SoftwareFJError):
    """Datos inválidos (formato, tipo o rango incorrecto)."""

    def __init__(self, mensaje):
        super().__init__(mensaje, "ERR_VALIDACION")


class ParametroFaltanteError(ValidacionError):
    """Falta un parámetro obligatorio."""

    def __init__(self, parametro):
        super().__init__(f"Falta el parámetro obligatorio '{parametro}'")
        self.codigo = "ERR_PARAMETRO_FALTANTE"
        self.parametro = parametro


class ClienteError(SoftwareFJError):
    """Error relacionado con un cliente (duplicado, inexistente...)."""

    def __init__(self, mensaje):
        super().__init__(mensaje, "ERR_CLIENTE")


class ServicioError(SoftwareFJError):
    """Error al crear o configurar un servicio."""

    def __init__(self, mensaje):
        super().__init__(mensaje, "ERR_SERVICIO")


class ServicioNoDisponibleError(ServicioError):
    """El servicio existe pero no está disponible para reservar."""

    def __init__(self, nombre_servicio):
        super().__init__(f"El servicio '{nombre_servicio}' no está disponible")
        self.codigo = "ERR_SERVICIO_NO_DISPONIBLE"


class ReservaError(SoftwareFJError):
    """Intento de reserva incorrecto."""

    def __init__(self, mensaje):
        super().__init__(mensaje, "ERR_RESERVA")


class OperacionNoPermitidaError(ReservaError):
    """Transición de estado no permitida (p. ej. cancelar algo ya procesado)."""

    def __init__(self, mensaje):
        super().__init__(mensaje)
        self.codigo = "ERR_OPERACION_NO_PERMITIDA"


class CalculoInconsistenteError(SoftwareFJError):
    """Un cálculo de costos produjo un resultado inválido."""

    def __init__(self, mensaje):
        super().__init__(mensaje, "ERR_CALCULO")
