# Excepciones propias del dominio y negocio

class ErrorDeNegocio(Exception):
    # Clase base para errores de lógica de negocio
    def __init__(self, mensaje: str):
        self.mensaje = mensaje
        super().__init__(self.mensaje)

    def __str__(self):
        return self.mensaje


class ClienteInactivoError(ErrorDeNegocio):
    # Ocurre cuando un cliente inactivo intenta realizar un pedido (R1)
    pass


class StockInsuficienteError(ErrorDeNegocio):
    # Ocurre cuando la cantidad pedida supera el stock disponible (R4)
    pass


class RegistroNoEncontradoError(ErrorDeNegocio):
    # Ocurre cuando no se encuentra un recurso solicitado
    pass


class ReglaNegocioInvalidaError(ErrorDeNegocio):
    # Ocurre ante violaciones de validaciones (R3: repetidos, > 500, etc.)
    pass
