import sqlite3
from typing import List
from fastapi import APIRouter, Depends, status, Query
from app.database import obtener_conexion
from app.controllers.controlador_cliente import ControladorCliente
from app.views.esquema_cliente import (
    EsquemaClienteCrear,
    EsquemaClienteActualizar,
    EsquemaClienteRespuesta
)

enrutador = APIRouter(prefix="/clientes", tags=["Clientes"])


# Ruta fija /buscar antes de /{id} para evitar que FastAPI interprete "buscar" como ID
@enrutador.get("/buscar", response_model=EsquemaClienteRespuesta)
def buscar_por_cuit(
    cuit: str = Query(..., pattern=r"^\d{11}$", description="CUIT de 11 digitos numericos"),
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorCliente.buscar_por_cuit(conn, cuit)


@enrutador.get("", response_model=List[EsquemaClienteRespuesta])
def listar_clientes(conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorCliente.listar_clientes(conn)


@enrutador.get("/{id}", response_model=EsquemaClienteRespuesta)
def obtener_cliente(id: int, conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorCliente.obtener_cliente(conn, id)


@enrutador.post("", response_model=EsquemaClienteRespuesta, status_code=status.HTTP_201_CREATED)
def crear_cliente(
    cliente: EsquemaClienteCrear,
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorCliente.crear_cliente(conn, cliente.model_dump())


@enrutador.put("/{id}", response_model=EsquemaClienteRespuesta)
def actualizar_cliente(
    id: int,
    cliente: EsquemaClienteActualizar,
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorCliente.actualizar_cliente(conn, id, cliente.model_dump(exclude_unset=True))


@enrutador.delete("/{id}")
def eliminar_cliente(id: int, conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorCliente.eliminar_cliente(conn, id)
