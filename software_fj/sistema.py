"""Gestor central: mantiene listas internas de clientes, servicios y reservas."""

# re: expresiones regulares, para limpiar el documento al buscar un cliente.
import re

# Clases y funciones del propio paquete que usa el sistema.
from .cliente import Cliente
from .excepciones import ClienteError, ReservaError, ServicioError, SoftwareFJError
from .registro import obtener_logger
from .reserva import Reserva


# Clase central (fachada): todo el programa trabaja a través de ella.
class SistemaSoftwareFJ:
    """Fachada del sistema. Ninguna operación detiene la aplicación: los
    errores se registran en el log y se devuelve ``None``."""

    # Constructor: crea las listas vacías (no hay base de datos).
    def __init__(self):
        # Lista privada de clientes registrados.
        self.__clientes = []
        # Lista privada de servicios creados.
        self.__servicios = []
        # Lista privada de reservas hechas.
        self.__reservas = []
        # Logger para escribir eventos y errores en logs/software_fj.log.
        self.log = obtener_logger()

    # Copias para no exponer las listas internas
    # (quien las lea no puede modificar las listas originales).
    @property
    def clientes(self):
        # Devuelve una copia de la lista de clientes.
        return list(self.__clientes)

    @property
    def servicios(self):
        # Devuelve una copia de la lista de servicios.
        return list(self.__servicios)

    @property
    def reservas(self):
        # Devuelve una copia de la lista de reservas.
        return list(self.__reservas)

    # --- Clientes --------------------------------------------------------
    # Registra un cliente nuevo; si algo falla, lo anota en el log y devuelve None.
    def registrar_cliente(self, nombre, documento, correo, telefono=None):
        # try/except/else: separa el caso de error del caso exitoso.
        try:
            # Crear el Cliente ejecuta todas sus validaciones.
            cliente = Cliente(nombre, documento, correo, telefono)
            # Revisa que no exista ya un cliente con el mismo documento.
            if any(c.documento == cliente.documento for c in self.__clientes):
                raise ClienteError(
                    f"Ya existe un cliente con el documento {cliente.documento}. "
                    "Usa otro número de documento")
        # Cualquier error propio del sistema se registra sin detener el programa.
        except SoftwareFJError as error:
            self.log.error(f"Registro de cliente fallido: {error}")
            # None indica que la operación no se realizó.
            return None
        # else: solo si no hubo errores.
        else:
            # Agrega el cliente a la lista interna.
            self.__clientes.append(cliente)
            # Registra el evento exitoso.
            self.log.info(f"Cliente registrado: {cliente}")
            # Devuelve el cliente creado.
            return cliente

    # Busca un cliente por documento; si no existe, lanza ClienteError.
    def buscar_cliente(self, documento):
        # Quita espacios, puntos y guiones para comparar solo números.
        documento = re.sub(r"[\s.\-]", "", str(documento))
        # Recorre la lista de clientes.
        for cliente in self.__clientes:
            # Si el documento coincide, devuelve ese cliente.
            if cliente.documento == documento:
                return cliente
        # Si terminó el ciclo sin encontrarlo, lanza un error.
        raise ClienteError(f"No existe cliente con documento {documento}")

    # --- Servicios -------------------------------------------------------
    # Crea un servicio de cualquier tipo. Recibe la CLASE (ReservaSala,
    # AlquilerEquipo o Asesoria) y sus parámetros.
    def crear_servicio(self, clase_servicio, *args, **kwargs):
        try:
            # Crea el objeto de la clase indicada con los parámetros recibidos.
            servicio = clase_servicio(*args, **kwargs)
        # Error propio del sistema (dato inválido, nivel inexistente, etc.).
        except SoftwareFJError as error:
            # Si el error viene encadenado ("from"), se muestra también su causa original.
            causa = f" (causa: {error.__cause__!r})" if error.__cause__ else ""
            # Registra el error en el log.
            self.log.error(f"Creación de servicio fallida: {error}{causa}")
            return None
        # TypeError: faltan parámetros o sobran (error de Python, no del sistema).
        except TypeError as error:
            self.log.error(f"Creación de servicio fallida, parámetros incorrectos: {error}")
            return None
        # else: solo si el servicio se creó bien.
        else:
            # Agrega el servicio a la lista interna.
            self.__servicios.append(servicio)
            # Registra el evento exitoso.
            self.log.info(f"Servicio creado: {servicio}")
            # Devuelve el servicio creado.
            return servicio

    # Busca un servicio por su nombre exacto.
    def buscar_servicio(self, nombre):
        # Recorre la lista de servicios.
        for servicio in self.__servicios:
            # Si el nombre coincide, lo devuelve.
            if servicio.nombre == nombre:
                return servicio
        # Si no lo encontró, lanza un error.
        raise ServicioError(f"No existe el servicio '{nombre}'")

    # --- Reservas --------------------------------------------------------
    # Crea una reserva a partir del documento del cliente y el nombre del servicio.
    def crear_reserva(self, documento, nombre_servicio, horas):
        try:
            # Busca el cliente (puede lanzar ClienteError).
            cliente = self.buscar_cliente(documento)
            # Busca el servicio (puede lanzar ServicioError).
            servicio = self.buscar_servicio(nombre_servicio)
            # Crea la reserva (puede lanzar ReservaError o ServicioNoDisponibleError).
            reserva = Reserva(cliente, servicio, horas)
        # Cualquier error del sistema se registra y la app sigue funcionando.
        except SoftwareFJError as error:
            # Si hay una causa encadenada, se agrega al mensaje.
            causa = f" (causa: {error.__cause__})" if error.__cause__ else ""
            self.log.error(f"Reserva fallida: {error}{causa}")
            return None
        # else: solo si la reserva se creó bien.
        else:
            # Agrega la reserva a la lista interna.
            self.__reservas.append(reserva)
            # Registra el evento exitoso.
            self.log.info(f"Reserva creada: {reserva}")
            # Devuelve la reserva creada.
            return reserva

    # Confirma una reserva usando el método común _ejecutar.
    def confirmar_reserva(self, reserva):
        return self._ejecutar(reserva, "confirmar")

    # Cancela una reserva usando el método común _ejecutar.
    def cancelar_reserva(self, reserva):
        return self._ejecutar(reserva, "cancelar")

    # Procesa (cobra) una reserva; los argumentos extra van a calcular_costo.
    def procesar_reserva(self, reserva, *args, **kwargs):
        return self._ejecutar(reserva, "procesar", *args, **kwargs)

    # Método interno que ejecuta cualquier acción sobre una reserva de forma segura.
    def _ejecutar(self, reserva, accion, *args, **kwargs):
        """Ejecuta una acción sobre una reserva con try/except/else/finally."""
        try:
            # Si la reserva es None, es porque su creación falló antes.
            if reserva is None:
                raise ReservaError(f"No hay reserva para {accion} (creación previa fallida)")
            # getattr obtiene el método por su nombre ("confirmar", "cancelar"
            # o "procesar") y lo ejecuta con los argumentos recibidos.
            resultado = getattr(reserva, accion)(*args, **kwargs)
        # Errores propios del sistema: se registran como ERROR.
        except SoftwareFJError as error:
            # Si hay una causa encadenada, se agrega al mensaje.
            causa = f" (causa: {error.__cause__})" if error.__cause__ else ""
            self.log.error(f"No se pudo {accion}: {error}{causa}")
            return None
        # Cualquier otro error inesperado: se registra como CRITICAL.
        except Exception as error:  # red de seguridad: nada detiene la app
            self.log.critical(f"Error inesperado al {accion}: {error!r}")
            return None
        # else: solo si la acción fue exitosa.
        else:
            # Registra el evento exitoso.
            self.log.info(f"Acción '{accion}' exitosa: {reserva}")
            # Devuelve el resultado (el total al procesar) o True si no hay resultado.
            return resultado if resultado is not None else True
        # finally: se ejecuta SIEMPRE, con o sin error.
        finally:
            # Deja constancia en el archivo de log de que la operación terminó.
            self.log.debug(f"Fin de la operación '{accion}'")

    # Devuelve un resumen con cantidades e ingresos totales.
    def resumen(self):
        return {
            # Cantidad de clientes registrados.
            "clientes": len(self.__clientes),
            # Cantidad de servicios creados.
            "servicios": len(self.__servicios),
            # Cantidad de reservas creadas.
            "reservas": len(self.__reservas),
            # Cuántas reservas quedaron PROCESADAS (True cuenta como 1 al sumar).
            "procesadas": sum(r.estado == Reserva.PROCESADA for r in self.__reservas),
            # Suma de los totales cobrados (las reservas sin total suman 0).
            "ingresos": round(sum(r.total or 0 for r in self.__reservas), 2),
        }
