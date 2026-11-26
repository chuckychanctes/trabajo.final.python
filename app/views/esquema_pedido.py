from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional


class EsquemaItemPedidoCrear(BaseModel):
    producto_id: int = Field(..., gt=0, description="Identificador del producto")
    cantidad: int = Field(..., gt=0, le=500, description="Cantidad entre 1 y 500 unidades")


class EsquemaPedidoCrear(BaseModel):
    cliente_id: int = Field(..., gt=0, description="Identificador del cliente")
    items: List[EsquemaItemPedidoCrear] = Field(..., min_length=1, description="Lista de renglones del pedido")


class EsquemaDetallePedidoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    producto_id: int
    nombre_producto: Optional[str] = None
    cantidad: int
    precio_unitario: float
    descuento_porcentaje: float
    subtotal: float


class EsquemaPedidoRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    cliente_id: int
    razon_social: Optional[str] = None
    cuit: Optional[str] = None
    fecha: str
    total: float
    detalles: Optional[List[EsquemaDetallePedidoRespuesta]] = None
