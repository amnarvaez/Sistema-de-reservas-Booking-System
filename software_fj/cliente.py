"""Clase Cliente con validaciones y encapsulación de datos personales."""

import re

from .entidad import EntidadBase
from .excepciones import ParametroFaltanteError, ValidacionError

_PATRON_CORREO = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
_PATRON_TELEFONO = re.compile(r"^\+?\d{7,15}$")


class Cliente(EntidadBase):
    """Cliente de Software FJ. Los datos personales son privados y se
    acceden mediante propiedades con validación."""

    def __init__(self, nombre, documento, correo, telefono=None):
        super().__init__("CLI")
        self.nombre = nombre
        self.documento = documento
        self.correo = correo
        self.telefono = telefono

    # --- Propiedades con validación -------------------------------------
    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if valor is None or str(valor).strip() == "":
            raise ParametroFaltanteError("nombre")
        valor = str(valor).strip()
        if len(valor) < 3 or not all(c.isalpha() or c.isspace() for c in valor):
            raise ValidacionError(f"Nombre inválido: '{valor}' (solo letras, mínimo 3)")
        self.__nombre = valor.title()

    @property
    def documento(self):
        return self.__documento

    @documento.setter
    def documento(self, valor):
        if valor is None or str(valor).strip() == "":
            raise ParametroFaltanteError("documento")
        valor = str(valor).strip()
        if not valor.isdigit() or not 6 <= len(valor) <= 12:
            raise ValidacionError(f"Documento inválido: '{valor}' (6 a 12 dígitos)")
        self.__documento = valor

    @property
    def correo(self):
        return self.__correo

    @correo.setter
    def correo(self, valor):
        if not valor:
            raise ParametroFaltanteError("correo")
        if not _PATRON_CORREO.match(str(valor)):
            raise ValidacionError(f"Correo inválido: '{valor}'")
        self.__correo = str(valor).lower()

    @property
    def telefono(self):
        return self.__telefono

    @telefono.setter
    def telefono(self, valor):
        if valor is not None and not _PATRON_TELEFONO.match(str(valor)):
            raise ValidacionError(f"Teléfono inválido: '{valor}'")
        self.__telefono = valor

    # --- Métodos de EntidadBase -----------------------------------------
    def validar(self):
        # Reasignar fuerza a pasar de nuevo por cada validación.
        self.nombre, self.documento, self.correo = self.nombre, self.documento, self.correo
        return True

    def describir(self):
        doc_oculto = "*" * (len(self.documento) - 4) + self.documento[-4:]
        return f"Cliente {self.id}: {self.nombre} (doc. {doc_oculto}, {self.correo})"
