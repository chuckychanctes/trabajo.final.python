from contextlib import asynccontextmanager
from fastapi import FastAPI
import uvicorn

from app.database import crear_tablas, cargar_datos_iniciales
from app.routes.rutas_producto import enrutador as rutas_producto
from app.routes.rutas_cliente import enrutador as rutas_cliente
from app.routes.rutas_pedido import enrutador as rutas_pedido


@asynccontextmanager
async def vida_util(app: FastAPI):
    # Lifespan: crea tablas y carga semillas al arrancar
    crear_tablas()
    cargar_datos_iniciales()
    yield


aplicacion = FastAPI(
    title="API Gestion de Distribuidora",
    description="API REST modular para gestion mayorista de pedidos, clientes y catalogo.",
    version="1.0.0",
    lifespan=vida_util
)

# Registro de enrutadores con alias
aplicacion.include_router(rutas_producto)
aplicacion.include_router(rutas_cliente)
aplicacion.include_router(rutas_pedido)


if __name__ == "__main__":
    uvicorn.run("main:aplicacion", host="127.0.0.1", port=8000, reload=True)
