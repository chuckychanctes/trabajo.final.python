import requests
from typing import Tuple, Any
from frontend.config import URL_BASE_API
from frontend.services.decoradores import manejar_errores_red


class ServicioProducto:
    # Capa de consumo de la API REST para la entidad Producto

    @staticmethod
    @manejar_errores_red
    def listar() -> Tuple[bool, Any]:
        resp = requests.get(f"{URL_BASE_API}/productos", timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al listar productos")

    @staticmethod
    @manejar_errores_red
    def buscar_por_nombre(nombre: str) -> Tuple[bool, Any]:
        # Pauta Desafio: Requerimiento B
        resp = requests.get(f"{URL_BASE_API}/productos/buscar", params={"nombre": nombre}, timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", f"No se encontraron productos con '{nombre}'")

    @staticmethod
    @manejar_errores_red
    def obtener_por_id(producto_id: int) -> Tuple[bool, Any]:
        resp = requests.get(f"{URL_BASE_API}/productos/{producto_id}", timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Producto no encontrado")

    @staticmethod
    @manejar_errores_red
    def crear(datos: dict) -> Tuple[bool, Any]:
        resp = requests.post(f"{URL_BASE_API}/productos", json=datos, timeout=5)
        if resp.status_code == 201:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al crear producto")

    @staticmethod
    @manejar_errores_red
    def actualizar(producto_id: int, datos: dict) -> Tuple[bool, Any]:
        resp = requests.put(f"{URL_BASE_API}/productos/{producto_id}", json=datos, timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al actualizar producto")

    @staticmethod
    @manejar_errores_red
    def eliminar(producto_id: int) -> Tuple[bool, Any]:
        resp = requests.delete(f"{URL_BASE_API}/productos/{producto_id}", timeout=5)
        if resp.status_code == 200:
            return True, resp.json().get("mensaje", "Producto eliminado")
        return False, resp.json().get("detail", "No se pudo eliminar el producto")
