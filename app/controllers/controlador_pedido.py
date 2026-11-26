import sqlite3
from typing import List, Dict, Any
from fastapi import HTTPException, status
from app.models.pedido import ModeloPedido
from app.controllers.reglas_descuento import DescuentoPorVolumen
from app.excepciones import (
    RegistroNoEncontradoError,
    ClienteInactivoError,
    StockInsuficienteError,
    ReglaNegocioInvalidaError
)


class ControladorPedido:
    # Orquesta la creacion y consulta de pedidos aplicando reglas R1 a R4

    @staticmethod
    def crear_pedido(conn: sqlite3.Connection, datos: dict) -> Dict[str, Any]:
        cliente_id = datos["cliente_id"]
        items = datos["items"]

        # R3: Validar que no haya productos repetidos usando un set de ids
        ids_vistos = set()
        for item in items:
            prod_id = item["producto_id"]
            if prod_id in ids_vistos:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"El pedido no puede repetir productos. ID repetido: {prod_id}."
                )
            ids_vistos.add(prod_id)

            # R3: Maximo 500 unidades por renglon
            if item["cantidad"] > 500:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"La cantidad no puede superar las 500 unidades por renglon."
                )

        # R2: Regla de descuento por volumen
        regla = DescuentoPorVolumen()

        try:
            pedido_id = ModeloPedido.crear_transaccion(conn, cliente_id, items, regla)
            return ControladorPedido.obtener_pedido(conn, pedido_id)
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        except (ClienteInactivoError, StockInsuficienteError, ReglaNegocioInvalidaError) as e:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error en base de datos al procesar el pedido: {e}"
            )

    @staticmethod
    def listar_pedidos(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
        filas = ModeloPedido.obtener_todos(conn)
        return [dict(f) for f in filas]

    @staticmethod
    def obtener_pedido(conn: sqlite3.Connection, pedido_id: int) -> Dict[str, Any]:
        try:
            cabecera = ModeloPedido.obtener_por_id(conn, pedido_id)
            detalles = ModeloPedido.obtener_detalles_por_pedido(conn, pedido_id)
            resultado = dict(cabecera)
            resultado["detalles"] = [dict(d) for d in detalles]
            return resultado
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
