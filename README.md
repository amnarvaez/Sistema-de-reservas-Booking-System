# Sistema Integral de Gestión de Clientes, Servicios y Reservas — Software FJ

Proyecto del **Ejercicio 1** del curso *Programación (213023)* —  Ingeniería Multimedia.

Sistema orientado a objetos en Python, **sin base de datos**, que gestiona clientes, servicios
(reservas de salas, alquiler de equipos y asesorías especializadas) y reservas. Toda la
información vive en objetos y listas; solo se usa un archivo para registrar eventos y errores.

## Requisitos
- Python 3.8 o superior. No necesita librerías externas.

## Cómo ejecutarlo
```bash
git clone https://github.com/amnarvaez/Sistema-de-reservas-Booking-System.git
cd Sistema-de-reservas-Booking-System
```

### Opción 1: interfaz gráfica
```bash
python interfaz.py
```
Se abre una ventana con cuatro pestañas:
- **Clientes:** registrar clientes y ver la lista.
- **Servicios:** crear una sala, un alquiler de equipo o una asesoría (los campos cambian según el tipo).
- **Reservas:** crear una reserva, y luego confirmarla, cancelarla o procesarla con IVA y descuento.
- **Registro (log):** todos los eventos en verde y los errores en rojo, en vivo.

Si un dato es inválido aparece un aviso con el error y la aplicación sigue funcionando.
El botón **Ejecutar simulación (16 operaciones)** corre la demostración completa dentro de la ventana.

![Interfaz gráfica](interfaz_reservas.png)

> En Linux, si falta Tkinter: `sudo apt install python3-tk`. En Windows y macOS ya viene con Python.

### Opción 2: simulación por consola
```bash
python main.py
```
La consola muestra 16 operaciones simuladas (válidas e inválidas) y el sistema termina sin
interrupciones.

En ambos casos el detalle queda en `logs/software_fj.log`.

## Estructura
```
├── interfaz.py              # Interfaz gráfica (Tkinter)
├── main.py                  # Simulación de 16 operaciones por consola
├── software_fj/
│   ├── entidad.py           # EntidadBase (clase abstracta general)
│   ├── cliente.py           # Cliente con validaciones y datos encapsulados
│   ├── servicios.py         # Servicio (abstracta) + ReservaSala, AlquilerEquipo, Asesoria
│   ├── reserva.py           # Reserva: confirmar, cancelar, procesar
│   ├── sistema.py           # SistemaSoftwareFJ: listas internas y orquestación
│   ├── excepciones.py       # Jerarquía de excepciones personalizadas
│   └── registro.py          # Configuración del archivo de logs
└── logs/                    # Se crea al ejecutar y guarda software_fj.log
```

## Cómo cumple cada requisito
| Requisito | Dónde |
|---|---|
| Clase abstracta general | `EntidadBase` (`entidad.py`) con `describir()` y `validar()` abstractos |
| Cliente con validaciones y encapsulación | `Cliente`: atributos privados (`__nombre`, `__documento`…) con propiedades que validan; el documento se muestra enmascarado |
| Servicio abstracto + 3 especializados | `Servicio` → `ReservaSala`, `AlquilerEquipo`, `Asesoria` sobrescriben `costo_base`, `describir` y `validar_parametros` (polimorfismo) |
| Reserva con cliente, servicio, duración y estado | `Reserva` con estados PENDIENTE → CONFIRMADA → PROCESADA / CANCELADA |
| Métodos sobrecargados | `Servicio.calcular_costo(horas)`, `(horas, True)`, `(horas, True, 0.10)`, `(horas, impuesto=0.08)`, `(horas, descuento=0.15)` |
| Excepciones personalizadas | `excepciones.py`: `ValidacionError`, `ParametroFaltanteError`, `ClienteError`, `ServicioError`, `ServicioNoDisponibleError`, `ReservaError`, `OperacionNoPermitidaError`, `CalculoInconsistenteError` |
| try/except | En todas las operaciones de `sistema.py` |
| try/except/else | `registrar_cliente`, `crear_servicio`, `crear_reserva` (el `else` guarda el objeto solo si no hubo error) |
| try/except/finally | `Reserva.procesar` libera el servicio; `SistemaSoftwareFJ._ejecutar` registra el fin de cada operación; `registro.py` |
| Encadenamiento (`raise … from …`) | Tarifa no numérica (`ValueError` → `ServicioError`), duración inválida (`ValidacionError` → `ReservaError`), cálculo (`CalculoInconsistenteError` → `ReservaError`) |
| Archivo de logs | `logs/software_fj.log` (INFO, ERROR, CRITICAL, DEBUG) |
| ≥ 10 operaciones | 16 operaciones en `main.py` (también desde el botón de la interfaz) |

## Autora
Angélica Narváez — desarrollo individual.

## Colaborar
¡Las contribuciones son bienvenidas! Lee [CONTRIBUTING.md](CONTRIBUTING.md): haz un fork,
crea una rama para tu cambio y envía un Pull Request hacia `main`. También puedes reportar
errores o ideas en **Issues**.
