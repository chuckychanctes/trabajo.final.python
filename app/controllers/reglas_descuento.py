from abc import ABC, abstractmethod


class ReglaDescuento(ABC):
    # Clase base abstracta para el calculo de descuentos por renglon (R2)

    @abstractmethod
    def calcular_porcentaje(self, cantidad: int) -> float:
        # Devuelve el porcentaje de descuento a aplicar (ej: 0.10 para 10%)
        pass


class SinDescuento(ReglaDescuento):
    # Aplica cuando la cantidad no alcanza el minimo para bonificacion

    def calcular_porcentaje(self, cantidad: int) -> float:
        return 0.0


class DescuentoPorVolumen(ReglaDescuento):
    # R2: De 10 a 49 unidades -> 10%; desde 50 unidades -> 15%

    def calcular_porcentaje(self, cantidad: int) -> float:
        if cantidad >= 50:
            return 0.15
        elif cantidad >= 10:
            return 0.10
        return 0.0
