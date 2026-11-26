import requests
from typing import Tuple, Any
from frontend.config import URL_BASE_API
from frontend.services.decoradores import manejar_errores_red


class ServicioCliente:
    # Capa de consumo de la API REST para la entidad Cliente

    @staticmethod
    @manejar_errores_red
    def listar() -> Tuple[bool, Any]:
        resp = requests.get(f"{URL_BASE_API}/clientes", timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al listar clientes")

    @staticmethod
    @manejar_errores_red
    def buscar_por_cuit(cuit: str) -> Tuple[bool, Any]:
        # Pauta Desafio: Requerimiento A
        resp = requests.get(f"{URL_BASE_API}/clientes/buscar", params={"cuit": cuit}, timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", f"No se encontro cliente con CUIT {cuit}")

    @staticmethod
    @manejar_errores_red
    def obtener_por_id(cliente_id: int) -> Tuple[bool, Any]:
        resp = requests.get(f"{URL_BASE_API}/clientes/{cliente_id}", timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Cliente no encontrado")

    @staticmethod
    @manejar_errores_red
    def crear(datos: dict) -> Tuple[bool, Any]:
        resp = requests.post(f"{URL_BASE_API}/clientes", json=datos, timeout=5)
        if resp.status_code == 201:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al crear cliente")

    @staticmethod
    @manejar_errores_red
    def actualizar(cliente_id: int, datos: dict) -> Tuple[bool, Any]:
        resp = requests.put(f"{URL_BASE_API}/clientes/{cliente_id}", json=datos, timeout=5)
        if resp.status_code == 200:
            return True, resp.json()
        return False, resp.json().get("detail", "Error al actualizar cliente")

    @staticmethod
    @manejar_errores_red
    def eliminar(cliente_id: int) -> Tuple[bool, Any]:
        resp = requests.delete(f"{URL_BASE_API}/clientes/{cliente_id}", timeout=5)
        if resp.status_code == 200:
            return True, resp.json().get("mensaje", "Cliente eliminado")
        return False, resp.json().get("detail", "No se pudo eliminar el cliente")
