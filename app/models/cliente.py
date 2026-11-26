import sqlite3
from typing import List, Optional
from app.excepciones import RegistroNoEncontradoError


class ModeloCliente:
    # Capa de acceso a datos para clientes con sentencias SQL preparadas

    @staticmethod
    def obtener_todos(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute("SELECT id, razon_social, cuit, email, telefono, estado FROM clientes ORDER BY id ASC;")
        return cursor.fetchall()

    @staticmethod
    def obtener_por_id(conn: sqlite3.Connection, cliente_id: int) -> sqlite3.Row:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, razon_social, cuit, email, telefono, estado FROM clientes WHERE id = ?;",
            (cliente_id,)
        )
        fila = cursor.fetchone()
        if fila is None:
            raise RegistroNoEncontradoError(f"No se encontro el cliente con ID {cliente_id}.")
        return fila

    @staticmethod
    def buscar_por_cuit(conn: sqlite3.Connection, cuit: str) -> sqlite3.Row:
        # Requerimiento A: busqueda exacta por dato unívoco
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, razon_social, cuit, email, telefono, estado FROM clientes WHERE cuit = ?;",
            (cuit,)
        )
        fila = cursor.fetchone()
        if fila is None:
            raise RegistroNoEncontradoError(f"No se encontro ningun cliente con el CUIT '{cuit}'.")
        return fila

    @staticmethod
    def crear(conn: sqlite3.Connection, datos: dict) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO clientes (razon_social, cuit, email, telefono, estado) VALUES (?, ?, ?, ?, ?);",
            (datos["razon_social"], datos["cuit"], datos.get("email"), datos.get("telefono"), datos.get("estado", "activo"))
        )
        conn.commit()
        return cursor.lastrowid

    @staticmethod
    def actualizar(conn: sqlite3.Connection, cliente_id: int, datos: dict) -> sqlite3.Row:
        # Asegura existencia antes de modificar
        ModeloCliente.obtener_por_id(conn, cliente_id)

        campos = []
        valores = []
        for clave, valor in datos.items():
            if valor is not None:
                campos.append(f"{clave} = ?")
                valores.append(valor)

        if campos:
            valores.append(cliente_id)
            consulta = f"UPDATE clientes SET {', '.join(campos)} WHERE id = ?;"
            cursor = conn.cursor()
            cursor.execute(consulta, tuple(valores))
            conn.commit()

        return ModeloCliente.obtener_por_id(conn, cliente_id)

    @staticmethod
    def eliminar(conn: sqlite3.Connection, cliente_id: int) -> bool:
        ModeloCliente.obtener_por_id(conn, cliente_id)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM clientes WHERE id = ?;", (cliente_id,))
        conn.commit()
        return cursor.rowcount > 0
