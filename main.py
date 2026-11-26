from contextlib import asynccontextmanager
from fastapi import FastAPI
import uvicorn

from app.database import crear_tablas, cargar_datos_iniciales
from app.routes.rutas_producto import enrutador as rutas_producto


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

# Registro de enrutadores
aplicacion.include_router(rutas_producto)


if __name__ == "__main__":
    uvicorn.run("main:aplicacion", host="127.0.0.1", port=8000, reload=True)
