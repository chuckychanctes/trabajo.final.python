from typing import List, Dict, Any


class Carrito:
    # Mantiene el estado de los items del pedido actual en memoria (sin HTTP)

    def __init__(self):
        # Lista privada de renglones
        self._items: List[Dict[str, Any]] = []

    @property
    def items(self) -> List[Dict[str, Any]]:
        return list(self._items)

    @property
    def total(self) -> float:
        # Suma de subtotales redondeada
        return round(sum(item["subtotal"] for item in self._items), 2)

    def agregar(self, producto_id: int, nombre: str, precio: float, cantidad: int, stock_disponible: int) -> bool:
        # Valida que no se repita el producto
        if any(item["producto_id"] == producto_id for item in self._items):
            return False

        # R2: Descuento por volumen
        porcentaje = 0.15 if cantidad >= 50 else (0.10 if cantidad >= 10 else 0.0)
        precio_con_desc = precio * (1.0 - porcentaje)
        subtotal = round(precio_con_desc * cantidad, 2)

        self._items.append({
            "producto_id": producto_id,
            "nombre": nombre,
            "precio": precio,
            "cantidad": cantidad,
            "descuento_porcentaje": porcentaje * 100,
            "subtotal": subtotal,
            "stock_disponible": stock_disponible
        })
        return True

    def quitar(self, producto_id: int) -> bool:
        longitud_original = len(self._items)
        self._items = [item for item in self._items if item["producto_id"] != producto_id]
        return len(self._items) < longitud_original

    def vaciar(self):
        self._items.clear()

    def esta_vacio(self) -> bool:
        return len(self._items) == 0
