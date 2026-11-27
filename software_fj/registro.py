"""Registro de eventos y errores en archivo de logs."""

import logging
import os

RUTA_LOGS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
ARCHIVO_LOG = os.path.join(RUTA_LOGS, "software_fj.log")


def obtener_logger(nombre="software_fj"):
    """Devuelve un logger que escribe en ``logs/software_fj.log`` y en consola.

    Si la carpeta de logs no se puede crear, el sistema sigue funcionando
    solo con salida por consola (la aplicación nunca se detiene por el log).
    """
    logger = logging.getLogger(nombre)
    if logger.handlers:
        return logger
    logger.setLevel(logging.DEBUG)
    formato = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s", "%Y-%m-%d %H:%M:%S"
    )
    try:
        os.makedirs(RUTA_LOGS, exist_ok=True)
        archivo = logging.FileHandler(ARCHIVO_LOG, encoding="utf-8")
    except OSError as error:
        print(f"Aviso: no se pudo abrir el archivo de logs ({error}). Solo consola.")
    else:
        archivo.setFormatter(formato)
        archivo.setLevel(logging.DEBUG)
        logger.addHandler(archivo)
    finally:
        consola = logging.StreamHandler()
        consola.setFormatter(logging.Formatter("%(levelname)-8s %(message)s"))
        consola.setLevel(logging.INFO)
        logger.addHandler(consola)
    return logger
