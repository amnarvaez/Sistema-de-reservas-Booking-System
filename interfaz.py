"""Interfaz gráfica sencilla (Tkinter) del Sistema Software FJ.

Ejecutar con:  python interfaz.py

Permite registrar clientes, crear servicios, hacer reservas (confirmar,
cancelar y procesar) y ver el registro de eventos y errores en vivo.
Usa exactamente las mismas clases del paquete ``software_fj`` que la
simulación por consola (main.py), así que todas las validaciones y
excepciones se aplican igual.
"""

import logging
import tkinter as tk
from tkinter import messagebox, ttk

from main import simular
from software_fj.servicios import AlquilerEquipo, Asesoria, ReservaSala
from software_fj.sistema import SistemaSoftwareFJ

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


def a_numero(texto):
    """Convierte texto a int o float; si no se puede, devuelve el texto tal cual
    para que el sistema lo rechace con su propia excepción y quede en el log."""
    texto = texto.strip()
    for conversor in (int, float):
        try:
            return conversor(texto)
        except ValueError:
            pass
    return texto


class ManejadorLogVentana(logging.Handler):
    """Envía cada mensaje del log a la pestaña "Registro" de la ventana."""

    def __init__(self, app):
        super().__init__(level=logging.INFO)
        self.app = app
        self.ultimo_error = None
        self.setFormatter(logging.Formatter("%(asctime)s  %(levelname)-8s %(message)s", "%H:%M:%S"))

    def emit(self, record):
        if record.levelno >= logging.ERROR:
            self.ultimo_error = record.getMessage()
        self.app.agregar_log(self.format(record), record.levelname)


class AplicacionSoftwareFJ(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Software FJ - Gestión de Clientes, Servicios y Reservas")
        self.geometry("1080x620")
        self.minsize(820, 520)

        self.sistema = SistemaSoftwareFJ()
        self.manejador = ManejadorLogVentana(self)
        self.sistema.log.addHandler(self.manejador)

        self._construir_barra_superior()
        self.pestanas = ttk.Notebook(self)
        self.pestanas.pack(fill="both", expand=True, padx=8, pady=4)
        self._pestana_clientes()
        self._pestana_servicios()
        self._pestana_reservas()
        self._pestana_registro()

        self.estado = tk.StringVar(value="Listo.")
        ttk.Label(self, textvariable=self.estado, relief="sunken", anchor="w",
                  padding=4).pack(fill="x", side="bottom")

    # ------------------------------------------------------------------ util
    def _ejecutar(self, accion, mensaje_ok):
        """Ejecuta una acción del sistema. El sistema nunca lanza excepciones
        hacia afuera: si devuelve None es que hubo un error (ya registrado)."""
        self.manejador.ultimo_error = None
        resultado = accion()
        self.refrescar()
        if resultado is None:
            error = self.manejador.ultimo_error or "Operación no realizada."
            self.estado.set("Error: " + error)
            messagebox.showerror("Operación no realizada", error)
        else:
            self.estado.set(mensaje_ok)
        return resultado

    def _formulario(self, padre, campos):
        entradas = {}
        for fila, (etiqueta, clave) in enumerate(campos):
            ttk.Label(padre, text=etiqueta).grid(row=fila, column=0, sticky="w", pady=3)
            entrada = ttk.Entry(padre, width=30)
            entrada.grid(row=fila, column=1, sticky="ew", pady=3, padx=(6, 0))
            entradas[clave] = entrada
        return entradas

    def _tabla(self, padre, columnas):
        marco = ttk.Frame(padre)
        tabla = ttk.Treeview(marco, columns=[c for c, _ in columnas], show="headings", height=12)
        for clave, (titulo, ancho) in [(c, t) for c, t in columnas]:
            tabla.heading(clave, text=titulo)
            tabla.column(clave, width=ancho, anchor="w")
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return marco, tabla

    # -------------------------------------------------------- barra superior
    def _construir_barra_superior(self):
        barra = ttk.Frame(self, padding=(8, 8, 8, 0))
        barra.pack(fill="x")
        ttk.Label(barra, text="Software FJ", font=("Segoe UI", 14, "bold")).pack(side="left")
        ttk.Button(barra, text="Ejecutar simulación (16 operaciones)",
                   command=self.ejecutar_simulacion).pack(side="right")

    def ejecutar_simulacion(self):
        simular(self.sistema)
        self.refrescar()
        self.pestanas.select(self.tab_registro)
        self.estado.set("Simulación terminada. El sistema siguió funcionando ante todos los errores.")

    # -------------------------------------------------------------- clientes
    def _pestana_clientes(self):
        tab = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(tab, text="Clientes")
        formulario = ttk.LabelFrame(tab, text="Registrar cliente", padding=10)
        formulario.pack(side="left", fill="y")
        self.ent_cliente = self._formulario(formulario, [
            ("Nombre", "nombre"), ("Documento", "documento"),
            ("Correo", "correo"), ("Teléfono (opcional)", "telefono")])
        ttk.Button(formulario, text="Registrar", command=self.registrar_cliente).grid(
            row=4, column=0, columnspan=2, pady=10, sticky="ew")

        marco, self.tabla_clientes = self._tabla(tab, [
            ("id", ("ID", 80)), ("nombre", ("Nombre", 160)),
            ("documento", ("Documento", 110)), ("correo", ("Correo", 200))])
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))

    def registrar_cliente(self):
        datos = {k: e.get() for k, e in self.ent_cliente.items()}
        cliente = self._ejecutar(
            lambda: self.sistema.registrar_cliente(
                datos["nombre"], datos["documento"], datos["correo"],
                datos["telefono"].strip() or None),
            f"Cliente {datos['nombre']} registrado.")
        if cliente:
            for entrada in self.ent_cliente.values():
                entrada.delete(0, "end")

    # ------------------------------------------------------------- servicios
    def _pestana_servicios(self):
        tab = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(tab, text="Servicios")
        formulario = ttk.LabelFrame(tab, text="Crear servicio", padding=10)
        formulario.pack(side="left", fill="y")

        ttk.Label(formulario, text="Tipo").grid(row=0, column=0, sticky="w")
        self.tipo_servicio = ttk.Combobox(formulario, values=list(TIPOS_SERVICIO),
                                          state="readonly", width=28)
        self.tipo_servicio.current(0)
        self.tipo_servicio.grid(row=0, column=1, pady=3, padx=(6, 0))
        self.tipo_servicio.bind("<<ComboboxSelected>>", lambda _e: self._campos_servicio())

        base = ttk.Frame(formulario)
        base.grid(row=1, column=0, columnspan=2, sticky="ew")
        self.ent_servicio = self._formulario(base, [("Nombre", "nombre"), ("Tarifa por hora ($)", "tarifa")])
        self.marco_extra = ttk.Frame(formulario)
        self.marco_extra.grid(row=2, column=0, columnspan=2, sticky="ew")
        ttk.Button(formulario, text="Crear servicio", command=self.crear_servicio).grid(
            row=3, column=0, columnspan=2, pady=10, sticky="ew")
        self._campos_servicio()

        marco, self.tabla_servicios = self._tabla(tab, [
            ("id", ("ID", 80)), ("descripcion", ("Descripción", 400)),
            ("disponible", ("Disponible", 80))])
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))

    def _campos_servicio(self):
        for hijo in self.marco_extra.winfo_children():
            hijo.destroy()
        clase = TIPOS_SERVICIO[self.tipo_servicio.get()]
        self.ent_extra = self._formulario(self.marco_extra, CAMPOS_EXTRA[clase])

    def crear_servicio(self):
        clase = TIPOS_SERVICIO[self.tipo_servicio.get()]
        nombre = self.ent_servicio["nombre"].get().strip()
        tarifa = a_numero(self.ent_servicio["tarifa"].get())
        extras = {}
        for clave, entrada in self.ent_extra.items():
            valor = entrada.get().strip()
            if clave in ("capacidad", "cantidad", "deposito"):
                valor = a_numero(valor) if valor else (0 if clave == "deposito" else None)
            extras[clave] = valor or ("junior" if clave == "nivel" else valor)
        self._ejecutar(lambda: self.sistema.crear_servicio(clase, nombre, tarifa, **extras),
                       f"Servicio '{nombre}' creado.")

    # -------------------------------------------------------------- reservas
    def _pestana_reservas(self):
        tab = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(tab, text="Reservas")
        izquierda = ttk.Frame(tab)
        izquierda.pack(side="left", fill="y")

        nueva = ttk.LabelFrame(izquierda, text="Nueva reserva", padding=10)
        nueva.pack(fill="x")
        ttk.Label(nueva, text="Cliente").grid(row=0, column=0, sticky="w")
        self.cmb_cliente = ttk.Combobox(nueva, state="readonly", width=26)
        self.cmb_cliente.grid(row=0, column=1, pady=3, padx=(6, 0))
        ttk.Label(nueva, text="Servicio").grid(row=1, column=0, sticky="w")
        self.cmb_servicio = ttk.Combobox(nueva, state="readonly", width=26)
        self.cmb_servicio.grid(row=1, column=1, pady=3, padx=(6, 0))
        ttk.Label(nueva, text="Duración (horas)").grid(row=2, column=0, sticky="w")
        self.ent_horas = ttk.Entry(nueva, width=28)
        self.ent_horas.grid(row=2, column=1, pady=3, padx=(6, 0))
        ttk.Button(nueva, text="Crear reserva", command=self.crear_reserva).grid(
            row=3, column=0, columnspan=2, pady=10, sticky="ew")

        acciones = ttk.LabelFrame(izquierda, text="Reserva seleccionada", padding=10)
        acciones.pack(fill="x", pady=(10, 0))
        self.con_iva = tk.BooleanVar(value=True)
        ttk.Checkbutton(acciones, text="Aplicar IVA (19 %)", variable=self.con_iva).grid(
            row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(acciones, text="Descuento (%)").grid(row=1, column=0, sticky="w")
        self.ent_descuento = ttk.Entry(acciones, width=10)
        self.ent_descuento.insert(0, "0")
        self.ent_descuento.grid(row=1, column=1, sticky="w", pady=3)
        for fila, (texto, comando) in enumerate([
                ("Confirmar", self.confirmar), ("Cancelar", self.cancelar),
                ("Procesar (calcular total)", self.procesar)], start=2):
            ttk.Button(acciones, text=texto, command=comando).grid(
                row=fila, column=0, columnspan=2, sticky="ew", pady=2)

        marco, self.tabla_reservas = self._tabla(tab, [
            ("id", ("ID", 70)), ("cliente", ("Cliente", 100)), ("servicio", ("Servicio", 120)),
            ("horas", ("Horas", 45)), ("estado", ("Estado", 95)), ("total", ("Total ($)", 95))])
        marco.pack(side="left", fill="both", expand=True, padx=(10, 0))

    def crear_reserva(self):
        if not self.cmb_cliente.get() or not self.cmb_servicio.get():
            messagebox.showwarning("Faltan datos", "Selecciona un cliente y un servicio.")
            return
        documento = self.cmb_cliente.get().split(" - ")[0]
        servicio = self.cmb_servicio.get()
        horas = a_numero(self.ent_horas.get())
        self._ejecutar(lambda: self.sistema.crear_reserva(documento, servicio, horas),
                       "Reserva creada en estado PENDIENTE.")

    def _reserva_seleccionada(self):
        seleccion = self.tabla_reservas.selection()
        if not seleccion:
            messagebox.showwarning("Sin selección", "Selecciona una reserva de la tabla.")
            return None
        for reserva in self.sistema.reservas:
            if reserva.id == seleccion[0]:
                return reserva
        return None

    def confirmar(self):
        reserva = self._reserva_seleccionada()
        if reserva:
            self._ejecutar(lambda: self.sistema.confirmar_reserva(reserva), "Reserva confirmada.")

    def cancelar(self):
        reserva = self._reserva_seleccionada()
        if reserva:
            self._ejecutar(lambda: self.sistema.cancelar_reserva(reserva), "Reserva cancelada.")

    def procesar(self):
        reserva = self._reserva_seleccionada()
        if not reserva:
            return
        try:
            descuento = float(self.ent_descuento.get().strip() or 0) / 100
        except ValueError:
            messagebox.showerror("Dato inválido", "El descuento debe ser un número (ej. 10).")
            return
        if self.con_iva.get():
            accion = lambda: self.sistema.procesar_reserva(reserva, True, descuento)
        else:
            accion = lambda: self.sistema.procesar_reserva(reserva, descuento=descuento)
        total = self._ejecutar(accion, "Reserva procesada.")
        if total:
            self.estado.set(f"Reserva procesada. Total a pagar: ${total:,.2f}")

    # -------------------------------------------------------------- registro
    def _pestana_registro(self):
        self.tab_registro = ttk.Frame(self.pestanas, padding=10)
        self.pestanas.add(self.tab_registro, text="Registro (log)")
        self.texto_log = tk.Text(self.tab_registro, wrap="word", font=("Consolas", 10),
                                 state="disabled")
        barra = ttk.Scrollbar(self.tab_registro, command=self.texto_log.yview)
        self.texto_log.configure(yscrollcommand=barra.set)
        self.texto_log.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        self.texto_log.tag_configure("ERROR", foreground="#c0392b")
        self.texto_log.tag_configure("CRITICAL", foreground="#ffffff", background="#c0392b")
        self.texto_log.tag_configure("INFO", foreground="#1e6b35")

    def agregar_log(self, linea, nivel):
        self.texto_log.configure(state="normal")
        self.texto_log.insert("end", linea + "\n", nivel)
        self.texto_log.see("end")
        self.texto_log.configure(state="disabled")

    # ------------------------------------------------------------- refrescar
    def refrescar(self):
        self.tabla_clientes.delete(*self.tabla_clientes.get_children())
        for c in self.sistema.clientes:
            self.tabla_clientes.insert("", "end", values=(c.id, c.nombre, c.documento, c.correo))

        self.tabla_servicios.delete(*self.tabla_servicios.get_children())
        for s in self.sistema.servicios:
            self.tabla_servicios.insert("", "end", values=(s.id, s.describir(),
                                                           "Sí" if s.disponible else "No"))

        self.tabla_reservas.delete(*self.tabla_reservas.get_children())
        for r in self.sistema.reservas:
            total = f"{r.total:,.2f}" if r.total is not None else ""
            self.tabla_reservas.insert("", "end", iid=r.id, values=(
                r.id, r.cliente.nombre, r.servicio.nombre, r.horas, r.estado, total))

        self.cmb_cliente["values"] = [f"{c.documento} - {c.nombre}" for c in self.sistema.clientes]
        self.cmb_servicio["values"] = [s.nombre for s in self.sistema.servicios]


if __name__ == "__main__":
    AplicacionSoftwareFJ().mainloop()
