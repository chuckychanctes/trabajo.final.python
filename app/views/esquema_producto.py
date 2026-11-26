from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


class EsquemaProductoCrear(BaseModel):
    nombre: str = Field(..., min_length=1, description="Nombre del producto")
    precio: float = Field(..., gt=0, description="Precio unitario mayor a cero")
    stock: int = Field(..., ge=0, description="Cantidad disponible mayor o igual a cero")
    stock_minimo: int = Field(default=5, ge=0, description="Punto de reposicion de stock")


class EsquemaProductoActualizar(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1)
    precio: Optional[float] = Field(None, gt=0)
    stock: Optional[int] = Field(None, ge=0)
    stock_minimo: Optional[int] = Field(None, ge=0)


class EsquemaProductoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    nombre: str
    precio: float
    stock: int
    stock_minimo: int
    stock_bajo: bool = False
