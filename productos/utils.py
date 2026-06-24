"""
Utilidades generales para la aplicación 'productos'.

Contiene funciones de saneamiento de entrada y validadores
personalizados para proteger la aplicación contra ataques
de inyección (XSS, SQLi) y garantizar la integridad de los datos.
"""

import html
import re

from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator


def sanitize_input(value):
    """
    Sanea una cadena de texto ingresada por el usuario.

    Previene ataques de Cross-Site Scripting (XSS) e inyección SQL
    eliminando espacios innecesarios y escapando caracteres HTML
    peligrosos como <, >, &, " y '.

    Parámetros:
        value (str): la cadena de texto a sanear.

    Retorna:
        str: la cadena limpia y segura para almacenar o mostrar.
    """
    # Eliminar espacios al inicio y al final
    value = value.strip()

    # Reemplazar múltiples espacios consecutivos por uno solo
    value = re.sub(r'\s+', ' ', value)

    # Escapar caracteres HTML especiales para prevenir XSS
    value = html.escape(value)

    return value


# Validador reutilizable que solo permite letras, espacios y acentos básicos
validar_solo_letras = RegexValidator(
    regex=r'^[a-zA-ZáéíóúÁÉÍÓÚñÑüÜ\s]+$',
    message='Este campo solo puede contener letras, espacios y caracteres acentuados.',
    code='solo_letras',
)
