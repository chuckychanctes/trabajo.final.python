import sqlite3
from typing import List, Dict, Any
from fastapi import HTTPException, status
from app.models.producto import ModeloProducto
from app.excepciones import RegistroNoEncontradoError


class ControladorProducto:
    # Orquesta operaciones de productos y aplica regla R6 (alerta de stock bajo)

    @staticmethod
    def _formatear_con_alerta(fila: sqlite3.Row) -> Dict[str, Any]:
        item = dict(fila)
        # R6: stock_bajo es verdadero si stock <= stock_minimo
        item["stock_bajo"] = item["stock"] <= item["stock_minimo"]
        return item

    @staticmethod
    def listar_productos(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
        filas = ModeloProducto.obtener_todos(conn)
        return [ControladorProducto._formatear_con_alerta(f) for f in filas]

    @staticmethod
    def buscar_productos(conn: sqlite3.Connection, nombre: str) -> List[Dict[str, Any]]:
        filas = ModeloProducto.buscar_por_nombre(conn, nombre)
        if not filas:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No se encontraron productos con el termino '{nombre}'."
            )
        return [ControladorProducto._formatear_con_alerta(f) for f in filas]

    @staticmethod
    def obtener_producto(conn: sqlite3.Connection, producto_id: int) -> Dict[str, Any]:
        try:
            fila = ModeloProducto.obtener_por_id(conn, producto_id)
            return ControladorProducto._formatear_con_alerta(fila)
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    @staticmethod
    def crear_producto(conn: sqlite3.Connection, datos: dict) -> Dict[str, Any]:
        try:
            nuevo_id = ModeloProducto.crear(conn, datos)
            fila = ModeloProducto.obtener_por_id(conn, nuevo_id)
            return ControladorProducto._formatear_con_alerta(fila)
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error al registrar el producto: {e}"
            )

    @staticmethod
    def actualizar_producto(conn: sqlite3.Connection, producto_id: int, datos: dict) -> Dict[str, Any]:
        try:
            fila = ModeloProducto.actualizar(conn, producto_id, datos)
            return ControladorProducto._formatear_con_alerta(fila)
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error al actualizar el producto: {e}"
            )

    @staticmethod
    def eliminar_producto(conn: sqlite3.Connection, producto_id: int) -> Dict[str, str]:
        try:
            ModeloProducto.eliminar(conn, producto_id)
            return {"mensaje": f"Producto con ID {producto_id} eliminado correctamente."}
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        except sqlite3.IntegrityError:
            # R5: Bloquea eliminacion si tiene pedidos asociados
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar el producto porque tiene pedidos registrados."
            )
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error al eliminar el producto: {e}"
            )
