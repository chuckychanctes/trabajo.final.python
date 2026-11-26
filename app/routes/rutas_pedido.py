import sqlite3
from typing import List
from fastapi import APIRouter, Depends, status
from app.database import obtener_conexion
from app.controllers.controlador_pedido import ControladorPedido
from app.views.esquema_pedido import (
    EsquemaPedidoCrear,
    EsquemaPedidoRespuesta
)

enrutador = APIRouter(prefix="/pedidos", tags=["Pedidos"])


@enrutador.post("", response_model=EsquemaPedidoRespuesta, status_code=status.HTTP_201_CREATED)
def crear_pedido(
    pedido: EsquemaPedidoCrear,
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorPedido.crear_pedido(conn, pedido.model_dump())


@enrutador.get("", response_model=List[EsquemaPedidoRespuesta])
def listar_pedidos(conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorPedido.listar_pedidos(conn)


@enrutador.get("/{id}", response_model=EsquemaPedidoRespuesta)
def obtener_pedido(id: int, conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorPedido.obtener_pedido(conn, id)
