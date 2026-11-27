"""Clase Cliente con validaciones y encapsulación de datos personales."""

# re: módulo de expresiones regulares, para revisar el formato de los datos.
import re

# Clase abstracta de la que hereda Cliente.
from .entidad import EntidadBase
# Excepciones personalizadas que se lanzan cuando un dato es inválido.
from .excepciones import ParametroFaltanteError, ValidacionError

# Patrón de correo válido: texto + "@" + dominio + "." + extensión.
_PATRON_CORREO = re.compile(r"^[\w.+-]+@[\w-]+\.[\w.-]+$")
# Patrón de teléfono válido: "+" opcional y entre 7 y 15 dígitos.
_PATRON_TELEFONO = re.compile(r"^\+?\d{7,15}$")
# Caracteres que se eliminan antes de validar documento y teléfono.
_SEPARADORES = re.compile(r"[\s.\-()]")  # espacios, puntos, guiones y paréntesis


# Cliente HEREDA de EntidadBase, así obtiene su id y fecha de creación.
class Cliente(EntidadBase):
    """Cliente de Software FJ. Los datos personales son privados y se
    acceden mediante propiedades con validación."""

    # Constructor: el teléfono es opcional (por defecto None).
    def __init__(self, nombre, documento, correo, telefono=None):
        # Llama al constructor de EntidadBase con el prefijo "CLI".
        super().__init__("CLI")
        # Cada asignación pasa por su "setter" (abajo), que valida el dato.
        # Si un dato es inválido se lanza una excepción y el cliente no se crea.
        self.nombre = nombre
        self.documento = documento
        self.correo = correo
        self.telefono = telefono

    # --- Propiedades con validación -------------------------------------
    # ENCAPSULACIÓN: los datos se guardan en atributos privados (__nombre, etc.)
    # y solo se leen o cambian a través de estas propiedades.

    # Lectura del nombre.
    @property
    def nombre(self):
        # Devuelve el nombre privado.
        return self.__nombre

    # Escritura del nombre (se ejecuta al hacer cliente.nombre = ...).
    @nombre.setter
    def nombre(self, valor):
        # Si viene vacío o con solo espacios, falta un dato obligatorio.
        if valor is None or str(valor).strip() == "":
            raise ParametroFaltanteError("nombre")
        # Une las palabras con un solo espacio (quita espacios repetidos).
        valor = " ".join(str(valor).split())  # quita espacios sobrantes
        # Debe tener al menos 3 caracteres y solo letras o espacios.
        if len(valor) < 3 or not all(c.isalpha() or c.isspace() for c in valor):
            raise ValidacionError(
                f"'{valor}' no es válido. Usa solo letras y espacios, mínimo 3 letras", "nombre")
        # Guarda el nombre con mayúscula inicial en cada palabra ("ana gómez" -> "Ana Gómez").
        self.__nombre = valor.title()

    # Lectura del documento.
    @property
    def documento(self):
        # Devuelve el documento privado.
        return self.__documento

    # Escritura del documento con validación.
    @documento.setter
    def documento(self, valor):
        # El documento es obligatorio.
        if valor is None or str(valor).strip() == "":
            raise ParametroFaltanteError("documento")
        # Quita puntos, espacios y guiones para aceptar formatos como 1.085.123.456.
        limpio = _SEPARADORES.sub("", str(valor))  # acepta 1.085.123.456
        # Debe tener solo dígitos y una longitud entre 6 y 12.
        if not limpio.isdigit() or not 6 <= len(limpio) <= 12:
            raise ValidacionError(
                f"'{valor}' no es válido. Debe tener solo números, entre 6 y 12 dígitos",
                "documento")
        # Guarda el documento ya limpio (solo números).
        self.__documento = limpio

    # Lectura del correo.
    @property
    def correo(self):
        # Devuelve el correo privado.
        return self.__correo

    # Escritura del correo con validación.
    @correo.setter
    def correo(self, valor):
        # Convierte a texto (None se vuelve "") y quita espacios de los extremos.
        valor = str(valor or "").strip()
        # El correo es obligatorio.
        if not valor:
            raise ParametroFaltanteError("correo")
        # Revisa que cumpla el formato nombre@dominio.ext.
        if not _PATRON_CORREO.match(valor):
            raise ValidacionError(
                f"'{valor}' no es válido. Ejemplo correcto: nombre@correo.com", "correo")
        # Guarda el correo en minúsculas.
        self.__correo = valor.lower()

    # Lectura del teléfono.
    @property
    def telefono(self):
        # Devuelve el teléfono privado (puede ser None).
        return self.__telefono

    # Escritura del teléfono con validación.
    @telefono.setter
    def telefono(self, valor):
        # Si no se envió teléfono, se guarda None y se termina.
        if valor is None or str(valor).strip() == "":
            self.__telefono = None  # el teléfono es opcional
            return
        # Quita espacios, puntos, guiones y paréntesis.
        limpio = _SEPARADORES.sub("", str(valor))  # acepta 300 123 4567, +57 300...
        # Revisa que tenga entre 7 y 15 dígitos (con "+" opcional).
        if not _PATRON_TELEFONO.match(limpio):
            raise ValidacionError(
                f"'{valor}' no es válido. Usa entre 7 y 15 dígitos (ej. 3001234567)",
                "teléfono")
        # Guarda el teléfono limpio.
        self.__telefono = limpio

    # --- Métodos de EntidadBase -----------------------------------------
    # Implementación obligatoria del método abstracto validar().
    def validar(self):
        # Reasignar fuerza a pasar de nuevo por cada validación.
        self.nombre, self.documento, self.correo = self.nombre, self.documento, self.correo
        # Si ningún setter lanzó excepción, el cliente es válido.
        return True

    # Implementación obligatoria del método abstracto describir().
    def describir(self):
        # Oculta el documento dejando visibles solo los 4 últimos dígitos
        # (protección de datos personales).
        doc_oculto = "*" * (len(self.documento) - 4) + self.documento[-4:]
        # Devuelve el texto que se muestra al imprimir el cliente.
        return f"Cliente {self.id}: {self.nombre} (doc. {doc_oculto}, {self.correo})"
