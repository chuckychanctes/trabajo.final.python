import sqlite3
from typing import List, Dict, Any
from fastapi import HTTPException, status
from app.models.cliente import ModeloCliente
from app.excepciones import RegistroNoEncontradoError


class ControladorCliente:
    # Orquesta operaciones de clientes y traduce excepciones de integridad a 400

    @staticmethod
    def listar_clientes(conn: sqlite3.Connection) -> List[Dict[str, Any]]:
        filas = ModeloCliente.obtener_todos(conn)
        return [dict(f) for f in filas]

    @staticmethod
    def buscar_por_cuit(conn: sqlite3.Connection, cuit: str) -> Dict[str, Any]:
        # Pauta Desafío: Requerimiento A
        try:
            fila = ModeloCliente.buscar_por_cuit(conn, cuit)
            return dict(fila)
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    @staticmethod
    def obtener_cliente(conn: sqlite3.Connection, cliente_id: int) -> Dict[str, Any]:
        try:
            fila = ModeloCliente.obtener_por_id(conn, cliente_id)
            return dict(fila)
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    @staticmethod
    def crear_cliente(conn: sqlite3.Connection, datos: dict) -> Dict[str, Any]:
        try:
            nuevo_id = ModeloCliente.crear(conn, datos)
            fila = ModeloCliente.obtener_por_id(conn, nuevo_id)
            return dict(fila)
        except sqlite3.IntegrityError as e:
            mensaje = str(e).lower()
            if "cuit" in mensaje:
                detalle = f"Ya existe un cliente registrado con el CUIT {datos.get('cuit')}."
            elif "email" in mensaje:
                detalle = f"Ya existe un cliente registrado con el email {datos.get('email')}."
            else:
                detalle = f"Error de duplicidad o integridad: {e}"
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detalle)
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error al registrar el cliente: {e}"
            )

    @staticmethod
    def actualizar_cliente(conn: sqlite3.Connection, cliente_id: int, datos: dict) -> Dict[str, Any]:
        try:
            fila = ModeloCliente.actualizar(conn, cliente_id, datos)
            return dict(fila)
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        except sqlite3.IntegrityError as e:
            mensaje = str(e).lower()
            if "cuit" in mensaje:
                detalle = f"Ya existe otro cliente con el CUIT {datos.get('cuit')}."
            elif "email" in mensaje:
                detalle = f"Ya existe otro cliente con el email {datos.get('email')}."
            else:
                detalle = f"Error de integridad al actualizar: {e}"
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detalle)
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error al actualizar el cliente: {e}"
            )

    @staticmethod
    def eliminar_cliente(conn: sqlite3.Connection, cliente_id: int) -> Dict[str, str]:
        try:
            ModeloCliente.eliminar(conn, cliente_id)
            return {"mensaje": f"Cliente con ID {cliente_id} eliminado correctamente."}
        except RegistroNoEncontradoError as e:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
        except sqlite3.IntegrityError:
            # R5: No se puede borrar si tiene pedidos asociados
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No se puede eliminar el cliente porque tiene pedidos registrados."
            )
        except sqlite3.Error as e:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Error al eliminar el cliente: {e}"
            )
