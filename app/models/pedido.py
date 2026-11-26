import sqlite3
from typing import List, Dict, Any
from app.excepciones import (
    RegistroNoEncontradoError,
    ClienteInactivoError,
    StockInsuficienteError
)
from app.controllers.reglas_descuento import ReglaDescuento


class ModeloPedido:
    # Capa de datos para pedidos con operacion transaccional atomica

    @staticmethod
    def crear_transaccion(
        conn: sqlite3.Connection,
        cliente_id: int,
        items: List[Dict[str, int]],
        regla: ReglaDescuento
    ) -> int:
        # Transaccion atomica: valida cliente, precios y existencias en la base,
        # inserta cabecera y detalles, descuenta stock y hace un unico commit o rollback
        cursor = conn.cursor()
        try:
            # 1. Verificar cliente y estado (R1)
            cursor.execute("SELECT id, estado FROM clientes WHERE id = ?;", (cliente_id,))
            cliente = cursor.fetchone()
            if cliente is None:
                raise RegistroNoEncontradoError(f"No existe el cliente con ID {cliente_id}.")
            if cliente["estado"] == "inactivo":
                raise ClienteInactivoError(f"El cliente con ID {cliente_id} se encuentra inactivo y no puede generar pedidos.")

            # 2. Validar cada item contra la base de datos (precios reales y stock)
            detalles_preparados = []
            total_pedido = 0.0

            for item in items:
                prod_id = item["producto_id"]
                cantidad = item["cantidad"]

                cursor.execute(
                    "SELECT id, nombre, precio, stock FROM productos WHERE id = ?;",
                    (prod_id,)
                )
                producto = cursor.fetchone()

                if producto is None:
                    raise RegistroNoEncontradoError(f"No existe el producto con ID {prod_id}.")

                if producto["stock"] < cantidad:
                    raise StockInsuficienteError(
                        f"Stock insuficiente para '{producto['nombre']}'. Solicitado: {cantidad}, disponible: {producto['stock']}."
                    )

                # Calcular descuento por volumen y subtotal
                porcentaje_descuento = regla.calcular_porcentaje(cantidad)
                precio_unitario = float(producto["precio"])
                descuento_aplicado = precio_unitario * porcentaje_descuento
                precio_con_descuento = precio_unitario - descuento_aplicado
                subtotal = round(precio_con_descuento * cantidad, 2)
                total_pedido += subtotal

                detalles_preparados.append({
                    "producto_id": prod_id,
                    "cantidad": cantidad,
                    "precio_unitario": precio_unitario,
                    "descuento_porcentaje": porcentaje_descuento * 100,
                    "subtotal": subtotal
                })

            total_pedido = round(total_pedido, 2)

            # 3. Insertar cabecera del pedido
            cursor.execute(
                "INSERT INTO pedidos (cliente_id, total) VALUES (?, ?);",
                (cliente_id, total_pedido)
            )
            pedido_id = cursor.lastrowid

            # 4. Insertar renglones de detalle y descontar stock en la misma transaccion (R4)
            for det in detalles_preparados:
                cursor.execute(
                    """
                    INSERT INTO detalle_pedido 
                    (pedido_id, producto_id, cantidad, precio_unitario, descuento_porcentaje, subtotal)
                    VALUES (?, ?, ?, ?, ?, ?);
                    """,
                    (
                        pedido_id,
                        det["producto_id"],
                        det["cantidad"],
                        det["precio_unitario"],
                        det["descuento_porcentaje"],
                        det["subtotal"]
                    )
                )

                # Descontar stock
                cursor.execute(
                    "UPDATE productos SET stock = stock - ? WHERE id = ?;",
                    (det["cantidad"], det["producto_id"])
                )

            # Unico commit al finalizar con exito
            conn.commit()
            return pedido_id

        except Exception:
            # Rollback total ante cualquier falla de validacion o de base
            conn.rollback()
            raise

    @staticmethod
    def obtener_todos(conn: sqlite3.Connection) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT p.id, p.cliente_id, p.fecha, p.total, c.razon_social, c.cuit
            FROM pedidos p
            JOIN clientes c ON p.cliente_id = c.id
            ORDER BY p.id DESC;
            """
        )
        return cursor.fetchall()

    @staticmethod
    def obtener_por_id(conn: sqlite3.Connection, pedido_id: int) -> sqlite3.Row:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT p.id, p.cliente_id, p.fecha, p.total, c.razon_social, c.cuit
            FROM pedidos p
            JOIN clientes c ON p.cliente_id = c.id
            WHERE p.id = ?;
            """,
            (pedido_id,)
        )
        fila = cursor.fetchone()
        if fila is None:
            raise RegistroNoEncontradoError(f"No se encontro el pedido con ID {pedido_id}.")
        return fila

    @staticmethod
    def obtener_detalles_por_pedido(conn: sqlite3.Connection, pedido_id: int) -> List[sqlite3.Row]:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT d.id, d.producto_id, d.cantidad, d.precio_unitario, d.descuento_porcentaje, d.subtotal,
                   pr.nombre as nombre_producto
            FROM detalle_pedido d
            JOIN productos pr ON d.producto_id = pr.id
            WHERE d.pedido_id = ?
            ORDER BY d.id ASC;
            """,
            (pedido_id,)
        )
        return cursor.fetchall()
