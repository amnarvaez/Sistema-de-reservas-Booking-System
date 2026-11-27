"""Simulación de operaciones del Sistema Integral Software FJ.

Ejecutar con:  python main.py
Los eventos y errores quedan en logs/software_fj.log
"""

from software_fj.servicios import AlquilerEquipo, Asesoria, ReservaSala
from software_fj.sistema import SistemaSoftwareFJ


def operacion(numero, titulo):
    print(f"\n=== Operación {numero:02d}: {titulo} ===")


def simular(sistema):
    """Ejecuta las 16 operaciones de prueba sobre ``sistema``."""
    sistema.log.info("===== Inicio de la simulación =====")

    # --- Clientes ---------------------------------------------------------
    operacion(1, "Registro de cliente válido")
    sistema.registrar_cliente("ana gómez", "1012345678", "ana@correo.com", "3001234567")

    operacion(2, "Registro de segundo cliente válido")
    sistema.registrar_cliente("Luis Pérez", "80123456", "luis.perez@empresa.co")

    operacion(3, "Registro inválido: correo mal formado")
    sistema.registrar_cliente("Carlos Ruiz", "52123456", "carlos-sin-arroba")

    operacion(4, "Registro inválido: falta el nombre")
    sistema.registrar_cliente("", "11122233", "x@y.com")

    operacion(5, "Registro inválido: documento duplicado")
    sistema.registrar_cliente("Ana Duplicada", "1012345678", "otra@correo.com")

    # --- Servicios --------------------------------------------------------
    operacion(6, "Creación correcta de los tres tipos de servicio")
    sistema.crear_servicio(ReservaSala, "Sala Andes", 50000, capacidad=10)
    sistema.crear_servicio(AlquilerEquipo, "Portátil", 8000, cantidad=3, deposito=20000)
    sistema.crear_servicio(Asesoria, "Arquitectura Cloud", 120000, area="Cloud", nivel="senior")

    operacion(7, "Creación incorrecta: tarifa no numérica (encadenamiento)")
    sistema.crear_servicio(ReservaSala, "Sala Fantasma", "cincuenta mil", capacidad=5)

    operacion(8, "Creación incorrecta: nivel de asesoría inexistente")
    sistema.crear_servicio(Asesoria, "Asesoría Legal", 90000, area="Legal", nivel="maestro")

    # --- Reservas ---------------------------------------------------------
    operacion(9, "Reserva exitosa: confirmar y procesar con IVA y descuento")
    r1 = sistema.crear_reserva("1012345678", "Sala Andes", 3)
    sistema.confirmar_reserva(r1)
    sistema.procesar_reserva(r1, True, 0.10)

    operacion(10, "Reserva exitosa: alquiler de equipos con impuesto propio")
    r2 = sistema.crear_reserva("80123456", "Portátil", 24)
    sistema.confirmar_reserva(r2)
    sistema.procesar_reserva(r2, impuesto=0.08)

    operacion(11, "Reserva fallida: duración fuera de rango")
    sistema.crear_reserva("80123456", "Arquitectura Cloud", 15)

    operacion(12, "Reserva fallida: cliente inexistente")
    sistema.crear_reserva("99999999", "Sala Andes", 2)

    operacion(13, "Reserva fallida: servicio no disponible (ya confirmado)")
    r3 = sistema.crear_reserva("1012345678", "Arquitectura Cloud", 2)
    sistema.confirmar_reserva(r3)
    sistema.crear_reserva("80123456", "Arquitectura Cloud", 1)

    operacion(14, "Operación no permitida: procesar una reserva cancelada")
    sistema.cancelar_reserva(r3)
    sistema.procesar_reserva(r3)

    operacion(15, "Cálculo inconsistente: descuento del 150 %")
    r4 = sistema.crear_reserva("80123456", "Arquitectura Cloud", 2)
    sistema.confirmar_reserva(r4)
    sistema.procesar_reserva(r4, descuento=1.5)

    operacion(16, "Operación sobre una reserva que no existe")
    sistema.confirmar_reserva(None)

    # --- Resumen ----------------------------------------------------------
    print("\n=== Resumen final ===")
    for reserva in sistema.reservas:
        print(" -", reserva)
    resumen = sistema.resumen()
    print(" ", resumen)
    sistema.log.info(f"===== Fin de la simulación: {resumen} =====")


def main():
    simular(SistemaSoftwareFJ())


if __name__ == "__main__":
    main()
