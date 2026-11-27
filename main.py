"""Simulación de operaciones del Sistema Integral Software FJ.

Ejecutar con:  python main.py
Los eventos y errores quedan en logs/software_fj.log
"""

# Se importan los tres tipos de servicio que se van a crear.
from software_fj.servicios import AlquilerEquipo, Asesoria, ReservaSala
# Se importa la clase central que gestiona clientes, servicios y reservas.
from software_fj.sistema import SistemaSoftwareFJ


# Función auxiliar que imprime un título para cada operación.
def operacion(numero, titulo):
    # :02d muestra el número con dos dígitos (01, 02, ...).
    print(f"\n=== Operación {numero:02d}: {titulo} ===")


# Ejecuta las 16 operaciones de prueba (válidas e inválidas).
# La usan tanto main() como el botón "Ejecutar simulación" de interfaz.py.
def simular(sistema):
    """Ejecuta las 16 operaciones de prueba sobre ``sistema``."""
    # Marca en el log el inicio de la simulación.
    sistema.log.info("===== Inicio de la simulación =====")

    # --- Clientes ---------------------------------------------------------
    # Caso válido: todos los datos correctos (el nombre se guarda como "Ana Gómez").
    operacion(1, "Registro de cliente válido")
    sistema.registrar_cliente("ana gómez", "1012345678", "ana@correo.com", "3001234567")

    # Caso válido: sin teléfono, porque es opcional.
    operacion(2, "Registro de segundo cliente válido")
    sistema.registrar_cliente("Luis Pérez", "80123456", "luis.perez@empresa.co")

    # Caso inválido: el correo no tiene "@" -> ValidacionError.
    operacion(3, "Registro inválido: correo mal formado")
    sistema.registrar_cliente("Carlos Ruiz", "52123456", "carlos-sin-arroba")

    # Caso inválido: nombre vacío -> ParametroFaltanteError.
    operacion(4, "Registro inválido: falta el nombre")
    sistema.registrar_cliente("", "11122233", "x@y.com")

    # Caso inválido: el documento ya pertenece a otro cliente -> ClienteError.
    operacion(5, "Registro inválido: documento duplicado")
    sistema.registrar_cliente("Ana Duplicada", "1012345678", "otra@correo.com")

    # --- Servicios --------------------------------------------------------
    # Se crea un servicio de cada tipo (herencia: los tres vienen de Servicio).
    operacion(6, "Creación correcta de los tres tipos de servicio")
    sistema.crear_servicio(ReservaSala, "Sala Andes", 50000, capacidad=10)
    sistema.crear_servicio(AlquilerEquipo, "Portátil", 8000, cantidad=3, deposito=20000)
    sistema.crear_servicio(Asesoria, "Arquitectura Cloud", 120000, area="Cloud", nivel="senior")

    # Caso inválido: tarifa en texto -> ValueError encadenado a ServicioError.
    operacion(7, "Creación incorrecta: tarifa no numérica (encadenamiento)")
    sistema.crear_servicio(ReservaSala, "Sala Fantasma", "cincuenta mil", capacidad=5)

    # Caso inválido: el nivel "maestro" no existe -> ServicioError.
    operacion(8, "Creación incorrecta: nivel de asesoría inexistente")
    sistema.crear_servicio(Asesoria, "Asesoría Legal", 90000, area="Legal", nivel="maestro")

    # --- Reservas ---------------------------------------------------------
    # Flujo completo: crear -> confirmar -> procesar con IVA (True) y 10 % de descuento.
    operacion(9, "Reserva exitosa: confirmar y procesar con IVA y descuento")
    r1 = sistema.crear_reserva("1012345678", "Sala Andes", 3)
    sistema.confirmar_reserva(r1)
    sistema.procesar_reserva(r1, True, 0.10)

    # Flujo completo usando otra variante del método sobrecargado (impuesto del 8 %).
    operacion(10, "Reserva exitosa: alquiler de equipos con impuesto propio")
    r2 = sistema.crear_reserva("80123456", "Portátil", 24)
    sistema.confirmar_reserva(r2)
    sistema.procesar_reserva(r2, impuesto=0.08)

    # Caso inválido: una asesoría admite máximo 8 horas -> ReservaError encadenado.
    operacion(11, "Reserva fallida: duración fuera de rango")
    sistema.crear_reserva("80123456", "Arquitectura Cloud", 15)

    # Caso inválido: ningún cliente tiene ese documento -> ClienteError.
    operacion(12, "Reserva fallida: cliente inexistente")
    sistema.crear_reserva("99999999", "Sala Andes", 2)

    # Se confirma una asesoría (queda ocupada) y luego se intenta reservarla otra vez.
    operacion(13, "Reserva fallida: servicio no disponible (ya confirmado)")
    r3 = sistema.crear_reserva("1012345678", "Arquitectura Cloud", 2)
    sistema.confirmar_reserva(r3)
    # Este intento falla con ServicioNoDisponibleError.
    sistema.crear_reserva("80123456", "Arquitectura Cloud", 1)

    # Se cancela r3 y luego se intenta procesarla -> OperacionNoPermitidaError.
    operacion(14, "Operación no permitida: procesar una reserva cancelada")
    sistema.cancelar_reserva(r3)
    sistema.procesar_reserva(r3)

    # Un descuento de 1.5 (150 %) es imposible -> CalculoInconsistenteError.
    operacion(15, "Cálculo inconsistente: descuento del 150 %")
    r4 = sistema.crear_reserva("80123456", "Arquitectura Cloud", 2)
    sistema.confirmar_reserva(r4)
    sistema.procesar_reserva(r4, descuento=1.5)

    # Se intenta confirmar una reserva que no existe (None) -> ReservaError.
    operacion(16, "Operación sobre una reserva que no existe")
    sistema.confirmar_reserva(None)

    # --- Resumen ----------------------------------------------------------
    # Muestra todas las reservas con su estado final.
    print("\n=== Resumen final ===")
    for reserva in sistema.reservas:
        # print() usa __str__, que llama a describir() (polimorfismo).
        print(" -", reserva)
    # Obtiene el resumen con cantidades e ingresos.
    resumen = sistema.resumen()
    # Lo imprime en pantalla.
    print(" ", resumen)
    # Y lo deja registrado en el log.
    sistema.log.info(f"===== Fin de la simulación: {resumen} =====")


# Punto de entrada del programa por consola.
def main():
    # Crea un sistema nuevo (listas vacías) y ejecuta la simulación.
    simular(SistemaSoftwareFJ())


# Este bloque solo se ejecuta si se corre "python main.py" directamente,
# no cuando otro archivo (como interfaz.py) importa este módulo.
if __name__ == "__main__":
    main()
