# Middleware personalizado de auditoría para la tienda en línea
# Los middlewares en Django se ejecutan en orden LIFO (último en entrar,
# primero en salir). Es decir, el último middleware definido en la lista
# MIDDLEWARE de settings.py es el primero en procesar la solicitud entrante
# y el último en procesar la respuesta saliente.

import logging
import time

# Se obtiene un logger con el nombre 'auditoria' para registrar
# los eventos de solicitud y respuesta de forma separada
logger = logging.getLogger('auditoria')


class AuditoriaMiddleware:
    """
    Middleware de auditoría para registrar información de cada solicitud HTTP.

    Este middleware intercepta todas las solicitudes entrantes y respuestas
    salientes, registrando información útil para auditoría y depuración:
    - Método HTTP (GET, POST, PUT, DELETE, etc.)
    - Ruta de la solicitud
    - Usuario autenticado o 'Anónimo'
    - Dirección IP del cliente
    - Marca de tiempo de la solicitud
    - Código de estado de la respuesta
    - Duración total del procesamiento de la solicitud

    Ciclo de vida del middleware:
    1. __init__: Se ejecuta una sola vez al iniciar el servidor.
       Recibe la función get_response que representa el siguiente
       middleware en la cadena o la vista final.
    2. __call__: Se ejecuta en cada solicitud HTTP.
       - Primero se ejecuta el código ANTES de llamar a get_response
         (procesamiento de la solicitud entrante).
       - Luego se llama a get_response(request) que pasa la solicitud
         al siguiente middleware o a la vista correspondiente.
       - Finalmente se ejecuta el código DESPUÉS de get_response
         (procesamiento de la respuesta saliente).

    Para activar este middleware, agregarlo en settings.py:
        MIDDLEWARE = [
            ...
            'productos.middleware.AuditoriaMiddleware',
        ]
    """

    def __init__(self, get_response):
        """
        Inicialización del middleware (se ejecuta una sola vez al arrancar).

        Recibe get_response, que es una referencia al siguiente middleware
        en la cadena o la vista final si este es el último middleware.
        """
        self.get_response = get_response

    def __call__(self, request):
        """
        Procesamiento de cada solicitud HTTP entrante y respuesta saliente.

        Este método se invoca automáticamente por Django en cada ciclo
        de solicitud/respuesta. Registra información de auditoría antes
        y después de que la solicitud sea procesada por la vista.
        """
        # --- Fase de solicitud (antes de la vista) ---

        # Registrar el momento exacto en que inicia el procesamiento
        tiempo_inicio = time.time()

        # Obtener el nombre del usuario autenticado o 'Anónimo'
        usuario = request.user if hasattr(request, 'user') and request.user.is_authenticated else 'Anónimo'

        # Obtener la dirección IP del cliente desde los encabezados HTTP
        # Se verifica primero HTTP_X_FORWARDED_FOR para soportar proxies reversos
        direccion_ip = request.META.get(
            'HTTP_X_FORWARDED_FOR',
            request.META.get('REMOTE_ADDR', 'Desconocida')
        )
        # Si hay múltiples IPs en X-Forwarded-For, tomar la primera (IP real del cliente)
        if ',' in direccion_ip:
            direccion_ip = direccion_ip.split(',')[0].strip()

        # Registrar la información de la solicitud entrante
        logger.info(
            'Solicitud recibida: método=%s ruta=%s usuario=%s ip=%s',
            request.method,
            request.path,
            usuario,
            direccion_ip,
        )

        # --- Procesar la solicitud (pasa al siguiente middleware o vista) ---
        response = self.get_response(request)

        # --- Fase de respuesta (después de la vista) ---

        # Calcular la duración total del procesamiento en milisegundos
        duracion_ms = (time.time() - tiempo_inicio) * 1000

        # Registrar la información de la respuesta saliente
        logger.info(
            'Respuesta enviada: estado=%s duración=%.2fms método=%s ruta=%s',
            response.status_code,
            duracion_ms,
            request.method,
            request.path,
        )

        return response
