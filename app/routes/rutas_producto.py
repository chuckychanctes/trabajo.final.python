import sqlite3
from typing import List
from fastapi import APIRouter, Depends, status, Query
from app.database import obtener_conexion
from app.controllers.controlador_producto import ControladorProducto
from app.views.esquema_producto import (
    EsquemaProductoCrear,
    EsquemaProductoActualizar,
    EsquemaProductoRespuesta
)

enrutador = APIRouter(prefix="/productos", tags=["Productos"])


# Rutas fijas declaradas primero para evitar colision con /{id}
@enrutador.get("/buscar", response_model=List[EsquemaProductoRespuesta])
def buscar_productos(
    nombre: str = Query(..., min_length=1, description="Nombre o termino de busqueda"),
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorProducto.buscar_productos(conn, nombre)


@enrutador.get("", response_model=List[EsquemaProductoRespuesta])
def listar_productos(conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorProducto.listar_productos(conn)


@enrutador.get("/{id}", response_model=EsquemaProductoRespuesta)
def obtener_producto(id: int, conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorProducto.obtener_producto(conn, id)


@enrutador.post("", response_model=EsquemaProductoRespuesta, status_code=status.HTTP_201_CREATED)
def crear_producto(
    producto: EsquemaProductoCrear,
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorProducto.crear_producto(conn, producto.model_dump())


@enrutador.put("/{id}", response_model=EsquemaProductoRespuesta)
def actualizar_producto(
    id: int,
    producto: EsquemaProductoActualizar,
    conn: sqlite3.Connection = Depends(obtener_conexion)
):
    return ControladorProducto.actualizar_producto(conn, id, producto.model_dump(exclude_unset=True))


@enrutador.delete("/{id}")
def eliminar_producto(id: int, conn: sqlite3.Connection = Depends(obtener_conexion)):
    return ControladorProducto.eliminar_producto(conn, id)
