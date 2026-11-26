from pydantic import BaseModel, Field, ConfigDict
from typing import Optional, Literal


class EsquemaClienteCrear(BaseModel):
    razon_social: str = Field(..., min_length=1, description="Nombre o razon social del cliente")
    cuit: str = Field(..., pattern=r"^\d{11}$", description="CUIT de 11 digitos numericos")
    email: Optional[str] = Field(None, description="Correo electronico unico")
    telefono: Optional[str] = Field(None, description="Numero de contacto")
    estado: Literal["activo", "inactivo"] = Field(default="activo", description="Estado del cliente")


class EsquemaClienteActualizar(BaseModel):
    razon_social: Optional[str] = Field(None, min_length=1)
    cuit: Optional[str] = Field(None, pattern=r"^\d{11}$")
    email: Optional[str] = None
    telefono: Optional[str] = None
    estado: Optional[Literal["activo", "inactivo"]] = None


class EsquemaClienteRespuesta(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    razon_social: str
    cuit: str
    email: Optional[str] = None
    telefono: Optional[str] = None
    estado: str
