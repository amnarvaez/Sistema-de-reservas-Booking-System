"""Excepciones personalizadas del sistema Software FJ.

Todas heredan de ``SoftwareFJError`` para poder capturarlas de forma
general cuando sea necesario, o de forma específica cuando se quiera
reaccionar a un error concreto.
"""

# Jerarquía de excepciones del sistema:
#
#   Exception (de Python)
#   └── SoftwareFJError                   -> error general del sistema
#       ├── ValidacionError               -> dato inválido
#       │   └── ParametroFaltanteError    -> dato obligatorio vacío
#       ├── ClienteError                  -> cliente duplicado o inexistente
#       ├── ServicioError                 -> servicio mal creado o inexistente
#       │   └── ServicioNoDisponibleError -> servicio ocupado
#       ├── ReservaError                  -> reserva incorrecta
#       │   └── OperacionNoPermitidaError -> cambio de estado no válido
#       └── CalculoInconsistenteError     -> costo con resultado inválido


# Excepción BASE personalizada: hereda de Exception, la clase de errores de Python.
class SoftwareFJError(Exception):
    """Excepción base de todo el sistema."""

    # Recibe el mensaje del error y un código para identificar su tipo.
    def __init__(self, mensaje, codigo="ERR_GENERAL"):
        # Llama al constructor de Exception para que Python guarde el mensaje.
        super().__init__(mensaje)
        # Guarda el mensaje para poder consultarlo después (error.mensaje).
        self.mensaje = mensaje
        # Guarda el código del error (ej. "ERR_VALIDACION").
        self.codigo = codigo

    # Define cómo se ve el error al imprimirlo: "[CODIGO] mensaje".
    def __str__(self):
        # Devuelve el texto con el código entre corchetes y el mensaje.
        return f"[{self.codigo}] {self.mensaje}"


# Error de datos inválidos: hereda de SoftwareFJError.
class ValidacionError(SoftwareFJError):
    """Datos inválidos (formato, tipo o rango incorrecto).

    ``campo`` indica qué dato falló, para mostrarlo claramente al usuario.
    """

    # Recibe el mensaje y, opcionalmente, el nombre del campo que falló.
    def __init__(self, mensaje, campo=None):
        # Si se indicó el campo, se antepone al mensaje para que sea más claro.
        if campo:
            # Ej.: "Campo 'correo': 'abc' no es válido..."
            mensaje = f"Campo '{campo}': {mensaje}"
        # Llama al constructor del padre con el código de validación.
        super().__init__(mensaje, "ERR_VALIDACION")
        # Guarda el campo para consultarlo si se necesita.
        self.campo = campo


# Caso particular de validación: falta un dato obligatorio.
class ParametroFaltanteError(ValidacionError):
    """Falta un parámetro obligatorio."""

    # Recibe solo el nombre del parámetro que falta.
    def __init__(self, parametro):
        # Construye el mensaje usando el constructor de ValidacionError.
        super().__init__(f"Falta el dato obligatorio '{parametro}'")
        # Reemplaza el código por uno más específico.
        self.codigo = "ERR_PARAMETRO_FALTANTE"
        # Guarda el nombre del parámetro faltante.
        self.parametro = parametro


# Errores relacionados con clientes.
class ClienteError(SoftwareFJError):
    """Error relacionado con un cliente (duplicado, inexistente...)."""

    # Recibe el mensaje y le asigna el código de cliente.
    def __init__(self, mensaje):
        # Llama al padre con el código "ERR_CLIENTE".
        super().__init__(mensaje, "ERR_CLIENTE")


# Errores al crear o buscar servicios.
class ServicioError(SoftwareFJError):
    """Error al crear o configurar un servicio."""

    # Recibe el mensaje y le asigna el código de servicio.
    def __init__(self, mensaje):
        # Llama al padre con el código "ERR_SERVICIO".
        super().__init__(mensaje, "ERR_SERVICIO")


# Caso particular de servicio: existe, pero está ocupado.
class ServicioNoDisponibleError(ServicioError):
    """El servicio existe pero no está disponible para reservar."""

    # Recibe el nombre del servicio que no está disponible.
    def __init__(self, nombre_servicio):
        # Construye el mensaje con el nombre del servicio.
        super().__init__(f"El servicio '{nombre_servicio}' no está disponible")
        # Reemplaza el código por uno más específico.
        self.codigo = "ERR_SERVICIO_NO_DISPONIBLE"


# Errores al intentar crear o manejar una reserva.
class ReservaError(SoftwareFJError):
    """Intento de reserva incorrecto."""

    # Recibe el mensaje y le asigna el código de reserva.
    def __init__(self, mensaje):
        # Llama al padre con el código "ERR_RESERVA".
        super().__init__(mensaje, "ERR_RESERVA")


# Caso particular de reserva: la acción no se permite en su estado actual.
class OperacionNoPermitidaError(ReservaError):
    """Transición de estado no permitida (p. ej. cancelar algo ya procesado)."""

    # Recibe el mensaje que explica por qué no se permite.
    def __init__(self, mensaje):
        # Usa el constructor de ReservaError.
        super().__init__(mensaje)
        # Reemplaza el código por uno más específico.
        self.codigo = "ERR_OPERACION_NO_PERMITIDA"


# Errores en los cálculos de costos (descuentos o impuestos absurdos, etc.).
class CalculoInconsistenteError(SoftwareFJError):
    """Un cálculo de costos produjo un resultado inválido."""

    # Recibe el mensaje y le asigna el código de cálculo.
    def __init__(self, mensaje):
        # Llama al padre con el código "ERR_CALCULO".
        super().__init__(mensaje, "ERR_CALCULO")
