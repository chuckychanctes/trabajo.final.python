import sqlite3
from typing import List, Optional
from app.excepciones import RegistroNoEncontradoError


class ModeloProducto:
    # Capa de acceso a datos para productos con SQL preparado

    @staticmethod
    def obtener_todos(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre, precio, stock, stock_minimo FROM productos ORDER BY id ASC;")
        return cursor.fetchall()

    @staticmethod
    def obtener_por_id(conn: sqlite3.Connection, producto_id: int) -> sqlite3.Row:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, nombre, precio, stock, stock_minimo FROM productos WHERE id = ?;",
            (producto_id,)
        )
        fila = cursor.fetchone()
        if fila is None:
            raise RegistroNoEncontradoError(f"No se encontro el producto con ID {producto_id}.")
        return fila

    @staticmethod
    def buscar_por_nombre(conn: sqlite3.Connection, nombre: str) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        # El comodin % va en el parametro para evitar inyeccion SQL
        parametro = f"%{nombre}%"
        cursor.execute(
            "SELECT id, nombre, precio, stock, stock_minimo FROM productos WHERE nombre LIKE ? ORDER BY nombre ASC;",
            (parametro,)
        )
        return cursor.fetchall()

    @staticmethod
    def crear(conn: sqlite3.Connection, datos: dict) -> int:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO productos (nombre, precio, stock, stock_minimo) VALUES (?, ?, ?, ?);",
            (datos["nombre"], datos["precio"], datos["stock"], datos.get("stock_minimo", 5))
        )
        conn.commit()
        return cursor.lastrowid

    @staticmethod
    def actualizar(conn: sqlite3.Connection, producto_id: int, datos: dict) -> sqlite3.Row:
        # Asegura existencia antes de modificar
        ModeloProducto.obtener_por_id(conn, producto_id)

        campos = []
        valores = []
        for clave, valor in datos.items():
            if valor is not None:
                campos.append(f"{clave} = ?")
                valores.append(valor)

        if campos:
            valores.append(producto_id)
            consulta = f"UPDATE productos SET {', '.join(campos)} WHERE id = ?;"
            cursor = conn.cursor()
            cursor.execute(consulta, tuple(valores))
            conn.commit()

        return ModeloProducto.obtener_por_id(conn, producto_id)

    @staticmethod
    def eliminar(conn: sqlite3.Connection, producto_id: int) -> bool:
        # Verifica existencia previa
        ModeloProducto.obtener_por_id(conn, producto_id)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM productos WHERE id = ?;", (producto_id,))
        conn.commit()
        return cursor.rowcount > 0
