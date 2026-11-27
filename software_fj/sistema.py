"""Gestor central: mantiene listas internas de clientes, servicios y reservas."""

from .cliente import Cliente
from .excepciones import ClienteError, ReservaError, ServicioError, SoftwareFJError
from .registro import obtener_logger
from .reserva import Reserva


class SistemaSoftwareFJ:
    """Fachada del sistema. Ninguna operación detiene la aplicación: los
    errores se registran en el log y se devuelve ``None``."""

    def __init__(self):
        self.__clientes = []
        self.__servicios = []
        self.__reservas = []
        self.log = obtener_logger()

    # Copias para no exponer las listas internas
    @property
    def clientes(self):
        return list(self.__clientes)

    @property
    def servicios(self):
        return list(self.__servicios)

    @property
    def reservas(self):
        return list(self.__reservas)

    # --- Clientes --------------------------------------------------------
    def registrar_cliente(self, nombre, documento, correo, telefono=None):
        try:
            if any(c.documento == str(documento).strip() for c in self.__clientes):
                raise ClienteError(f"Ya existe un cliente con documento {documento}")
            cliente = Cliente(nombre, documento, correo, telefono)
        except SoftwareFJError as error:
            self.log.error(f"Registro de cliente fallido: {error}")
            return None
        else:
            self.__clientes.append(cliente)
            self.log.info(f"Cliente registrado: {cliente}")
            return cliente

    def buscar_cliente(self, documento):
        for cliente in self.__clientes:
            if cliente.documento == str(documento):
                return cliente
        raise ClienteError(f"No existe cliente con documento {documento}")

    # --- Servicios -------------------------------------------------------
    def crear_servicio(self, clase_servicio, *args, **kwargs):
        try:
            servicio = clase_servicio(*args, **kwargs)
        except SoftwareFJError as error:
            causa = f" (causa: {error.__cause__!r})" if error.__cause__ else ""
            self.log.error(f"Creación de servicio fallida: {error}{causa}")
            return None
        except TypeError as error:
            self.log.error(f"Creación de servicio fallida, parámetros incorrectos: {error}")
            return None
        else:
            self.__servicios.append(servicio)
            self.log.info(f"Servicio creado: {servicio}")
            return servicio

    def buscar_servicio(self, nombre):
        for servicio in self.__servicios:
            if servicio.nombre == nombre:
                return servicio
        raise ServicioError(f"No existe el servicio '{nombre}'")

    # --- Reservas --------------------------------------------------------
    def crear_reserva(self, documento, nombre_servicio, horas):
        try:
            cliente = self.buscar_cliente(documento)
            servicio = self.buscar_servicio(nombre_servicio)
            reserva = Reserva(cliente, servicio, horas)
        except SoftwareFJError as error:
            causa = f" (causa: {error.__cause__})" if error.__cause__ else ""
            self.log.error(f"Reserva fallida: {error}{causa}")
            return None
        else:
            self.__reservas.append(reserva)
            self.log.info(f"Reserva creada: {reserva}")
            return reserva

    def confirmar_reserva(self, reserva):
        return self._ejecutar(reserva, "confirmar")

    def cancelar_reserva(self, reserva):
        return self._ejecutar(reserva, "cancelar")

    def procesar_reserva(self, reserva, *args, **kwargs):
        return self._ejecutar(reserva, "procesar", *args, **kwargs)

    def _ejecutar(self, reserva, accion, *args, **kwargs):
        """Ejecuta una acción sobre una reserva con try/except/else/finally."""
        try:
            if reserva is None:
                raise ReservaError(f"No hay reserva para {accion} (creación previa fallida)")
            resultado = getattr(reserva, accion)(*args, **kwargs)
        except SoftwareFJError as error:
            causa = f" (causa: {error.__cause__})" if error.__cause__ else ""
            self.log.error(f"No se pudo {accion}: {error}{causa}")
            return None
        except Exception as error:  # red de seguridad: nada detiene la app
            self.log.critical(f"Error inesperado al {accion}: {error!r}")
            return None
        else:
            self.log.info(f"Acción '{accion}' exitosa: {reserva}")
            return resultado if resultado is not None else True
        finally:
            self.log.debug(f"Fin de la operación '{accion}'")

    def resumen(self):
        return {
            "clientes": len(self.__clientes),
            "servicios": len(self.__servicios),
            "reservas": len(self.__reservas),
            "procesadas": sum(r.estado == Reserva.PROCESADA for r in self.__reservas),
            "ingresos": round(sum(r.total or 0 for r in self.__reservas), 2),
        }
