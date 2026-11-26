from functools import wraps
import requests


def manejar_errores_red(metodo):
    # Decorador que centraliza el manejo de fallas de conexion con la API
    # Devuelve siempre una tupla (ok: bool, dato_o_mensaje: Any)
    @wraps(metodo)
    def envoltura(*args, **kwargs):
        try:
            return metodo(*args, **kwargs)
        except requests.exceptions.ConnectionError:
            return False, "No se pudo conectar con el servidor. Verifica que este encendido."
        except requests.exceptions.Timeout:
            return False, "La solicitud al servidor tardo demasiado tiempo en responder."
        except requests.exceptions.RequestException as e:
            return False, f"Error de comunicacion con el servidor: {e}"
    return envoltura
