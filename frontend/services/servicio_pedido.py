import requests
from typing import Tuple, Any
from frontend.config import URL_BASE_API
from frontend.services.decoradores import manejar_errores_red


class ServicioPedido:
    # Capa de consumo de la API REST para Pedidos

    @staticmethod
    @manejar_errores_red
    def crear(cliente_id: int, items: list) -> Tuple[bool, Any]:
        payload = {
            "cliente_id": cliente_id,
            "items": [{"producto_id": i["producto_id"], "cantidad": i["cantidad"]} for i in items]
        }
        resp = requests.post(f"{URL_BASE_API}/pedidos", json=payload, timeout=5)
        if resp.status_code == 201:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al procesar el pedido")

    @staticmethod
    @manejar_errores_red
    def listar() -> Tuple[bool, Any]:
        resp = requests.get(f"{URL_BASE_API}/pedidos", timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al listar pedidos")

    @staticmethod
    @manejar_errores_red
    def obtener_por_id(pedido_id: int) -> Tuple[bool, Any]:
        resp = requests.get(f"{URL_BASE_API}/pedidos/{pedido_id}", timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Pedido no encontrado")
