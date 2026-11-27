"""Interfaz gráfica sencilla (Tkinter) del Sistema Software FJ.

Ejecutar con:  python interfaz.py

Permite registrar clientes, crear servicios, hacer reservas (confirmar,
cancelar y procesar) y ver el registro de eventos y errores en vivo.
Usa exactamente las mismas clases del paquete ``software_fj`` que la
simulación por consola (main.py), así que todas las validaciones y
excepciones se aplican igual.
"""

# logging: para mostrar en la ventana los mensajes del registro del sistema.
import logging
# tkinter: librería estándar de Python para crear ventanas.
import tkinter as tk
# messagebox: ventanas emergentes de aviso; ttk: controles con estilo moderno.
from tkinter import messagebox, ttk

# Reutiliza la simulación de 16 operaciones definida en main.py.
from main import simular
# Los tres tipos de servicio que se pueden crear desde la ventana.
from software_fj.servicios import AlquilerEquipo, Asesoria, ReservaSala
# La clase central del sistema.
from software_fj.sistema import SistemaSoftwareFJ

# Relaciona el texto que ve el usuario en la lista desplegable con la clase real.
TIPOS_SERVICIO = {
    "Reserva de sala": ReservaSala,
    "Alquiler de equipo": AlquilerEquipo,
    "Asesoría especializada": Asesoria,
}

# Campos extra que pide cada tipo de servicio: (etiqueta, nombre del parámetro)
CAMPOS_EXTRA = {
    ReservaSala: [("Capacidad (personas)", "capacidad")],
    AlquilerEquipo: [("Cantidad de equipos", "cantidad"), ("Depósito ($)", "deposito")],
    Asesoria: [("Área", "area"), ("Nivel (junior/senior/experto)", "nivel")],
}


# Convierte el texto escrito por el usuario en número cuando es posible.
def a_numero(texto):
    """Convierte texto a int o float; si no se puede, devuelve el texto tal cual
    para que el sistema lo rechace con su propia excepción y quede en el log."""
    # Quita espacios al inicio y al final.
    texto = texto.strip()
    # Intenta primero convertir a entero y luego a decimal.
    for conversor in (int, float):
        try:
            # Si la conversión funciona, devuelve el número.
            return conversor(texto)
        except ValueError:
            # Si falla, prueba con el siguiente conversor.
            pass
    # Si ninguno funcionó, devuelve el texto original.
    return texto


# Manejador de logging propio: hereda de logging.Handler y envía cada
# mensaje del log a la pestaña "Registro" de la ventana.
class ManejadorLogVentana(logging.Handler):
    """Envía cada mensaje del log a la pestaña "Registro" de la ventana."""

    # Recibe la aplicación (ventana) donde se mostrarán los mensajes.
    def __init__(self, app):
        # Solo recibe mensajes de nivel INFO o superior.
        super().__init__(level=logging.INFO)
        # Guarda la referencia a la ventana.
        self.app = app
        # Guarda el último error, para mostrarlo en una ventana emergente.
        self.ultimo_error = None
        # Formato de cada línea: hora, nivel y mensaje.
        self.setFormatter(logging.Formatter("%(asctime)s  %(levelname)-8s %(message)s", "%H:%M:%S"))

    # Python llama a emit() cada vez que el sistema registra un mensaje.
    def emit(self, record):
        # Si el mensaje es ERROR o CRITICAL, se recuerda como último error.
        if record.levelno >= logging.ERROR:
            self.ultimo_error = record.getMessage()
        # Agrega la línea formateada a la pestaña de registro, con color por nivel.
        self.app.agregar_log(self.format(record), record.levelname)


# Ventana principal: hereda de tk.Tk (la ventana raíz de Tkinter).
class AplicacionSoftwareFJ(tk.Tk):
    # Constructor: arma toda la ventana.
    def __init__(self):
        # Inicializa la ventana de Tkinter.
        super().__init__()
        # Título de la ventana.
        self.title("Software FJ - Gestión de Clientes, Servicios y Reservas")
        # Tamaño inicial (ancho x alto en píxeles).
        self.geometry("1080x620")
        # Tamaño mínimo al que se puede reducir.
        self.minsize(820, 520)

        # Crea el sistema (mismas clases que main.py).
        self.sistema = SistemaSoftwareFJ()
        # Crea el manejador que lleva los mensajes del log a la ventana.
        self.manejador = ManejadorLogVentana(self)
        # Lo conecta al logger del sistema.
        self.sistema.log.addHandler(self.manejador)

        # Construye la barra superior con el título y el botón de simulación.
        self._construir_barra_superior()
        # Notebook = contenedor de pestañas.
        self.pestanas = ttk.Notebook(self)
        # Lo ubica ocupando todo el espacio disponible.
        self.pestanas.pack(fill="both", expand=True, padx=8, pady=4)
        # Crea cada una de las cuatro pestañas.
        self._pestana_clientes()
        self._pestana_servicios()
        self._pestana_reservas()
        self._pestana_registro()

        # Variable de texto para la barra de estado inferior.
        self.estado = tk.StringVar(value="Listo.")
        # Barra de estado en la parte de abajo de la ventana.
        ttk.Label(self, textvariable=self.estado, relief="sunken", anchor="w",
                  padding=4).pack(fill="x", side="bottom")

    # ------------------------------------------------------------------ util
    # Ejecuta una acción del sistema y muestra el resultado al usuario.
    def _ejecutar(self, accion, mensaje_ok):
        """Ejecuta una acción del sistema. El sistema nunca lanza excepciones
        hacia afuera: si devuelve None es que hubo un error (ya registrado)."""
        # Borra el último error antes de ejecutar.
        self.manejador.ultimo_error = None
        # Ejecuta la acción (una función lambda que llama al sistema).
        resultado = accion()
        # Actualiza las tablas con los datos nuevos.
        self.refrescar()
        # None significa que la operación falló.
        if resultado is None:
            # Toma el último error registrado o un mensaje genérico.
            error = self.manejador.ultimo_error or "Operación no realizada."
            # "Registro de cliente fallido: [ERR_X] detalle" -> título + detalle
            titulo, _, detalle = error.partition(": [")
            # Quita el código "[ERR_X]" y deja solo el detalle legible.
            detalle = detalle.split("] ", 1)[-1] if detalle else error
            # Muestra el error en la barra de estado.
            self.estado.set(f"Error: {detalle}")
            # Muestra una ventana emergente con el error.
            messagebox.showerror(titulo or "Operación no realizada",
                                 f"{titulo}.\n\n{detalle}\n\nCorrige el dato y vuelve a intentarlo.")
        else:
            # Si funcionó, muestra el mensaje de éxito en la barra de estado.
            self.estado.set(mensaje_ok)
        # Devuelve el resultado para que quien llamó lo use si quiere.
        return resultado

    # Crea un formulario de etiquetas + cajas de texto dentro de "padre".
    def _formulario(self, padre, campos):
        # Diccionario: nombre del campo -> caja de texto.
        entradas = {}
        # Crea una fila por cada campo.
        for fila, (etiqueta, clave) in enumerate(campos):
            # Etiqueta en la columna 0.
            ttk.Label(padre, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=3)
            # Caja de texto en la columna 1.
            entrada = ttk.Entry(padre, width=30)
            entrada.grid(row=fila, column=1, sticky="ew", pady=3, padx=(6, 0))
            # Guarda la caja para leer su valor después.
            entradas[clave] = entrada
        # Devuelve todas las cajas de texto.
        return entradas

    # Crea una tabla (Treeview) con barra de desplazamiento.
    def _tabla(self, padre, columnas):
        # Marco que agrupa la tabla y su barra.
        marco = ttk.Frame(padre)
        # Tabla con las columnas indicadas (solo encabezados, sin árbol).
        tabla = ttk.Treeview(marco, columns=[c for c, _ in columnas], show="headings", height=12)
        # Configura el título y el ancho de cada columna.
        for clave, (titulo, ancho) in [(c, t) for c, t in columnas]:
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho, anchor="w")
        # Barra de desplazamiento vertical conectada a la tabla.
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        # Ubica la tabla a la izquierda y la barra a la derecha.
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        # Devuelve el marco (para ubicarlo) y la tabla (para llenarla).
        return marco, tabla

    # -------------------------------------------------------- barra superior
    # Crea la franja superior con el nombre de la empresa y el botón de simulación.
    def _construir_barra_superior(self):
        # Marco horizontal en la parte de arriba.
        barra = ttk.Frame(self, padding=(8, 8, 8, 0))
        barra.pack(fill="x")
        # Título "Software FJ" a la izquierda.
        ttk.Label(barra, text="Software FJ", font=("Segoe UI", 14, "bold")).pack(side="left")
        # Botón a la derecha que ejecuta las 16 operaciones de main.py.
        ttk.Button(barra, text="Ejecutar simulación (16 operaciones)",
                   command=self.ejecutar_simulacion).pack(side="right")

    # Acción del botón de simulación.
    def ejecutar_simulacion(self):
        # Ejecuta las mismas 16 operaciones de main.py sobre este sistema.
        simular(self.sistema)
        # Actualiza las tablas.
        self.refrescar()
        # Cambia a la pestaña de registro para ver los eventos y errores.
        self.pestanas.select(self.tab_registro)
        # Mensaje final en la barra de estado.
        self.estado.set("Simulación terminada. El sistema siguió funcionando ante todos los errores.")

    # -------------------------------------------------------------- clientes
    # Construye la pestaña "Clientes".
    def _pestana_clientes(self):
        # Marco de la pestaña.
        tab = ttk.Frame(self.pestanas, padding=10)
        # La agrega al contenedor de pestañas.
        self.pestanas.add(tab, text="Clientes")
        # Recuadro con título para el formulario.
        formulario = ttk.LabelFrame(tab, text="Registrar cliente", padding=10)
        formulario.pack(side="left", fill="y")
        # Crea las cajas de texto del cliente.
        self.ent_cliente = self._formulario(formulario, [
            ("Nombre", "nombre"), ("Documento", "documento"),
            ("Correo", "correo"), ("Teléfono (opcional)", "telefono")])
        # Botón que llama a registrar_cliente().
        ttk.Button(formulario, text="Registrar", command=self.registrar_cliente).grid(
            row=4, column=0, columnspan=2, pady=10, sticky="ew")

        # Tabla que lista los clientes registrados.
        marco, self.tabla_clientes = self._tabla(tab, [
            ("id", ("ID", 80)), ("nombre", ("Nombre", 160)),
            ("documento", ("Documento", 110)), ("correo", ("Correo", 200))])
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))

    # Acción del botón "Registrar".
    def registrar_cliente(self):
        # Lee el texto de cada caja del formulario.
        datos = {k: e.get() for k, e in self.ent_cliente.items()}
        # Llama al sistema; si el teléfono está vacío se envía None.
        cliente = self._ejecutar(
            lambda: self.sistema.registrar_cliente(
                datos["nombre"], datos["documento"], datos["correo"],
                datos["telefono"].strip() or None),
            f"Cliente {datos['nombre']} registrado.")
        # Si se registró, limpia el formulario.
        if cliente:
            for entrada in self.ent_cliente.values():
                entrada.delete(0, "end")

    # ------------------------------------------------------------- servicios
    # Construye la pestaña "Servicios".
    def _pestana_servicios(self):
        # Marco de la pestaña y su registro en el contenedor.
        tab = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(tab, text="Servicios")
        # Recuadro del formulario.
        formulario = ttk.LabelFrame(tab, text="Crear servicio", padding=10)
        formulario.pack(side="left", fill="y")

        # Lista desplegable para elegir el tipo de servicio.
        ttk.Label(formulario, text="Tipo").grid(row=0, column=0, sticky="w")
        self.tipo_servicio = ttk.Combobox(formulario, values=list(TIPOS_SERVICIO),
                                          state="readonly", width=28)
        # Selecciona por defecto la primera opción.
        self.tipo_servicio.current(0)
        self.tipo_servicio.grid(row=0, column=1, pady=3, padx=(6, 0))
        # Al cambiar de tipo, se redibujan los campos extra.
        self.tipo_servicio.bind("<<ComboboxSelected>>", lambda _e: self._campos_servicio())

        # Campos comunes a todos los servicios: nombre y tarifa.
        base = ttk.Frame(formulario)
        base.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.ent_servicio = self._formulario(base, [("Nombre", "nombre"), ("Tarifa por hora ($)", "tarifa")])
        # Marco donde se ponen los campos propios de cada tipo.
        self.marco_extra = ttk.Frame(formulario)
        self.marco_extra.grid(row=2, column=0, columnspan=2, sticky="ew")
        # Botón que llama a crear_servicio().
        ttk.Button(formulario, text="Crear servicio", command=self.crear_servicio).grid(
            row=3, column=0, columnspan=2, pady=10, sticky="ew")
        # Dibuja los campos extra del tipo seleccionado al inicio.
        self._campos_servicio()

        # Tabla que lista los servicios creados.
        marco, self.tabla_servicios = self._tabla(tab, [
            ("id", ("ID", 80)), ("descripcion", ("Descripción", 400)),
            ("disponible", ("Disponible", 80))])
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))

    # Cambia los campos extra según el tipo de servicio elegido.
    def _campos_servicio(self):
        # Borra los campos que había antes.
        for hijo in self.marco_extra.winfo_children():
            hijo.destroy()
        # Obtiene la clase del tipo elegido.
        clase = TIPOS_SERVICIO[self.tipo_servicio.get()]
        # Crea los campos propios de esa clase.
        self.ent_extra = self._formulario(self.marco_extra, CAMPOS_EXTRA[clase])

    # Acción del botón "Crear servicio".
    def crear_servicio(self):
        # Clase del tipo de servicio elegido.
        clase = TIPOS_SERVICIO[self.tipo_servicio.get()]
        # Nombre escrito por el usuario.
        nombre = self.ent_servicio["nombre"].get().strip()
        # Tarifa convertida a número (si es texto, el sistema la rechazará).
        tarifa = a_numero(self.ent_servicio["tarifa"].get())
        # Diccionario con los parámetros extra (capacidad, cantidad, área...).
        extras = {}
        for clave, entrada in self.ent_extra.items():
            # Texto escrito en el campo.
            valor = entrada.get().strip()
            # Los campos numéricos se convierten; el depósito vacío vale 0.
            if clave in ("capacidad", "cantidad", "deposito"):
                valor = a_numero(valor) if valor else (0 if clave == "deposito" else None)
            # Si el nivel está vacío se usa "junior" por defecto.
            extras[clave] = valor or ("junior" if clave == "nivel" else valor)
        # Llama al sistema con la clase y los parámetros (**extras los pasa por nombre).
        self._ejecutar(lambda: self.sistema.crear_servicio(clase, nombre, tarifa, **extras),
                       f"Servicio '{nombre}' creado.")

    # -------------------------------------------------------------- reservas
    # Construye la pestaña "Reservas".
    def _pestana_reservas(self):
        # Marco de la pestaña y su registro en el contenedor.
        tab = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(tab, text="Reservas")
        # Columna izquierda con los formularios.
        izquierda = ttk.Frame(tab)
        izquierda.pack(side="left", fill="y")

        # Recuadro "Nueva reserva".
        nueva = ttk.LabelFrame(izquierda, text="Nueva reserva", padding=10)
        nueva.pack(fill="x")
        # Lista desplegable de clientes.
        ttk.Label(nueva, text="Cliente").grid(row=0, column=0, sticky="w")
        self.cmb_cliente = ttk.Combobox(nueva, state="readonly", width=26)
        self.cmb_cliente.grid(row=0, column=1, pady=3, padx=(6, 0))
        # Lista desplegable de servicios.
        ttk.Label(nueva, text="Servicio").grid(row=1, column=0, sticky="w")
        self.cmb_servicio = ttk.Combobox(nueva, state="readonly", width=26)
        self.cmb_servicio.grid(row=1, column=1, pady=3, padx=(6, 0))
        # Caja de texto para la duración.
        ttk.Label(nueva, text="Duración (horas)").grid(row=2, column=0, sticky="w")
        self.ent_horas = ttk.Entry(nueva, width=28)
        self.ent_horas.grid(row=2, column=1, pady=3, padx=(6, 0))
        # Botón que llama a crear_reserva().
        ttk.Button(nueva, text="Crear reserva", command=self.crear_reserva).grid(
            row=3, column=0, columnspan=2, pady=10, sticky="ew")

        # Recuadro de acciones sobre la reserva elegida en la tabla.
        acciones = ttk.LabelFrame(izquierda, text="Reserva seleccionada", padding=10)
        acciones.pack(fill="x", pady=(10, 0))
        # Casilla para aplicar o no el IVA (marcada por defecto).
        self.con_iva = tk.BooleanVar(value=True)
        ttk.Checkbutton(acciones, text="Aplicar IVA (19 %)", variable=self.con_iva).grid(
            row=0, column=0, columnspan=2, sticky="w")
        # Caja para el porcentaje de descuento (0 por defecto).
        ttk.Label(acciones, text="Descuento (%)").grid(row=1, column=0, sticky="w")
        self.ent_descuento = ttk.Entry(acciones, width=10)
        self.ent_descuento.insert(0, "0")
        self.ent_descuento.grid(row=1, column=1, sticky="w", pady=3)
        # Crea los tres botones: Confirmar, Cancelar y Procesar.
        for fila, (texto, comando) in enumerate([
                ("Confirmar", self.confirmar), ("Cancelar", self.cancelar),
                ("Procesar (calcular total)", self.procesar)], start=2):
            ttk.Button(acciones, text=texto, command=comando).grid(
                row=fila, column=0, columnspan=2, sticky="ew", pady=2)

        # Tabla que lista las reservas con su estado y total.
        marco, self.tabla_reservas = self._tabla(tab, [
            ("id", ("ID", 70)), ("cliente", ("Cliente", 100)), ("servicio", ("Servicio", 120)),
            ("horas", ("Horas", 45)), ("estado", ("Estado", 95)), ("total", ("Total ($)", 95))])
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))

    # Acción del botón "Crear reserva".
    def crear_reserva(self):
        # Verifica que se haya elegido un cliente y un servicio.
        if not self.cmb_cliente.get() or not self.cmb_servicio.get():
            messagebox.showwarning("Faltan datos", "Selecciona un cliente y un servicio.")
            return
        # La opción se ve como "documento - nombre"; se toma solo el documento.
        documento = self.cmb_cliente.get().split(" - ")[0]
        # Nombre del servicio elegido.
        servicio = self.cmb_servicio.get()
        # Horas convertidas a número.
        horas = a_numero(self.ent_horas.get())
        # Llama al sistema para crear la reserva.
        self._ejecutar(lambda: self.sistema.crear_reserva(documento, servicio, horas),
                       "Reserva creada en estado PENDIENTE.")

    # Devuelve la reserva seleccionada en la tabla, o None si no hay ninguna.
    def _reserva_seleccionada(self):
        # Fila(s) seleccionada(s) en la tabla.
        seleccion = self.tabla_reservas.selection()
        # Si no hay selección, avisa al usuario.
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona una reserva de la tabla.")
            return None
        # Busca la reserva cuyo id coincide con la fila seleccionada.
        for reserva in self.sistema.reservas:
            if reserva.id == seleccion[0]:
                return reserva
        # Si no la encontró, devuelve None.
        return None

    # Acción del botón "Confirmar".
    def confirmar(self):
        # Obtiene la reserva seleccionada.
        reserva = self._reserva_seleccionada()
        # Si hay una, pide al sistema confirmarla.
        if reserva:
            self._ejecutar(lambda: self.sistema.confirmar_reserva(reserva), "Reserva confirmada.")

    # Acción del botón "Cancelar".
    def cancelar(self):
        # Obtiene la reserva seleccionada.
        reserva = self._reserva_seleccionada()
        # Si hay una, pide al sistema cancelarla.
        if reserva:
            self._ejecutar(lambda: self.sistema.cancelar_reserva(reserva), "Reserva cancelada.")

    # Acción del botón "Procesar (calcular total)".
    def procesar(self):
        # Obtiene la reserva seleccionada; si no hay, termina.
        reserva = self._reserva_seleccionada()
        if not reserva:
            return
        # Convierte el descuento escrito (ej. 10) a fracción (0.10).
        try:
            descuento = float(self.ent_descuento.get().strip() or 0) / 100
        # Si no es un número, avisa y termina.
        except ValueError:
            messagebox.showerror("Dato inválido", "El descuento debe ser un número (ej. 10).")
            return
        # Elige la variante del método sobrecargado según la casilla de IVA.
        if self.con_iva.get():
            # Con IVA: procesar(True, descuento).
            accion = lambda: self.sistema.procesar_reserva(reserva, True, descuento)
        else:
            # Sin IVA: procesar(descuento=...).
            accion = lambda: self.sistema.procesar_reserva(reserva, descuento=descuento)
        # Ejecuta la acción; si funciona, devuelve el total.
        total = self._ejecutar(accion, "Reserva procesada.")
        # Muestra el total en la barra de estado.
        if total:
            self.estado.set(f"Reserva procesada. Total a pagar: ${total:,.2f}")

    # -------------------------------------------------------------- registro
    # Construye la pestaña "Registro (log)" donde se ven eventos y errores.
    def _pestana_registro(self):
        # Marco de la pestaña (se guarda para poder seleccionarla luego).
        self.tab_registro = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(self.tab_registro, text="Registro (log)")
        # Área de texto de solo lectura para mostrar el log.
        self.texto_log = tk.Text(self.tab_registro, wrap="word", font=("Consolas", 10),
                                 state="disabled")
        # Barra de desplazamiento conectada al área de texto.
        barra = ttk.Scrollbar(self.tab_registro, command=self.texto_log.yview)
        self.texto_log.configure(yscrollcommand=barra.set)
        self.texto_log.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        # Colores por nivel: errores en rojo, críticos con fondo rojo, info en verde.
        self.texto_log.tag_configure("ERROR", foreground="#c0392b")
        self.texto_log.tag_configure("CRITICAL", foreground="#ffffff", background="#c0392b")
        self.texto_log.tag_configure("INFO", foreground="#1e6b35")

    # Agrega una línea al área de registro (la llama ManejadorLogVentana).
    def agregar_log(self, linea, nivel):
        # Habilita la escritura temporalmente.
        self.texto_log.configure(state="normal")
        # Inserta la línea al final con el color de su nivel.
        self.texto_log.insert("end", linea + "\n", nivel)
        # Desplaza la vista hasta la última línea.
        self.texto_log.see("end")
        # Vuelve a dejar el área como solo lectura.
        self.texto_log.configure(state="disabled")

    # ------------------------------------------------------------- refrescar
    # Vuelve a llenar las tablas y listas con los datos actuales del sistema.
    def refrescar(self):
        # Vacía la tabla de clientes y la vuelve a llenar.
        self.tabla_clientes.delete(*self.tabla_clientes.get_children())
        for c in self.sistema.clientes:
            self.tabla_clientes.insert("", "end", values=(c.id, c.nombre, c.documento, c.correo))

        # Vacía la tabla de servicios y la vuelve a llenar.
        self.tabla_servicios.delete(*self.tabla_servicios.get_children())
        for s in self.sistema.servicios:
            self.tabla_servicios.insert("", "end", values=(s.id, s.describir(),
                                                           "Sí" if s.disponible else "No"))

        # Vacía la tabla de reservas y la vuelve a llenar.
        self.tabla_reservas.delete(*self.tabla_reservas.get_children())
        for r in self.sistema.reservas:
            # El total solo se muestra si la reserva ya fue procesada.
            total = f"{r.total:,.2f}" if r.total is not None else ""
            # iid=r.id permite saber qué reserva eligió el usuario.
            self.tabla_reservas.insert("", "end", iid=r.id, values=(
                r.id, r.cliente.nombre, r.servicio.nombre, r.horas, r.estado, total))

        # Actualiza las opciones de las listas desplegables de la pestaña Reservas.
        self.cmb_cliente["values"] = [f"{c.documento} - {c.nombre}" for c in self.sistema.clientes]
        self.cmb_servicio["values"] = [s.nombre for s in self.sistema.servicios]


# Solo abre la ventana si se ejecuta "python interfaz.py" directamente.
if __name__ == "__main__":
    # Crea la ventana y la mantiene abierta esperando acciones del usuario.
    AplicacionSoftwareFJ().mainloop()
