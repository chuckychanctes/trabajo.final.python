import customtkinter as ctk
from frontend.config import COLORES


class TarjetaBase(ctk.CTkFrame):
    # Estructura base para tarjetas del listado con borde y contenedor de acciones

    def __init__(self, parent, **kwargs):
        super().__init__(
            parent,
            corner_radius=8,
            border_width=1,
            border_color=COLORES["borde"],
            fg_color=COLORES["fondo_tarjeta"],
            **kwargs
        )
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)

        # Panel izquierdo para datos descriptivos
        self.contenedor_info = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_info.grid(row=0, column=0, sticky="nsew", padx=15, pady=10)

        # Panel derecho para botones de accion (Editar / Eliminar)
        self.contenedor_acciones = ctk.CTkFrame(self, fg_color="transparent")
        self.contenedor_acciones.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)


class TarjetaProducto(TarjetaBase):
    # Renderiza la informacion de un producto aplicando R6 (alerta de stock bajo)

    def __init__(self, parent, producto: dict, on_editar, on_eliminar, **kwargs):
        super().__init__(parent, **kwargs)

        es_stock_bajo = producto.get("stock_bajo", False)
        # Operador ternario para borde de alerta
        color_borde = COLORES["alerta"] if es_stock_bajo else COLORES["borde"]
        self.configure(border_color=color_borde)

        nombre = producto.get("nombre", "")
        precio = producto.get("precio", 0.0)
        stock = producto.get("stock", 0)
        stock_min = producto.get("stock_minimo", 5)

        # Titulo y precio
        self.lbl_titulo = ctk.CTkLabel(
            self.contenedor_info,
            text=f"#{producto['id']} {nombre}",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w"
        )
        self.lbl_titulo.pack(fill="x")

        # Detalle de stock y precio
        texto_stock = f"Stock: {stock} (Min: {stock_min})" + (" - ¡STOCK BAJO!" if es_stock_bajo else "")
        color_stock = COLORES["alerta"] if es_stock_bajo else COLORES["texto_atenuado"]

        self.lbl_subtitulo = ctk.CTkLabel(
            self.contenedor_info,
            text=f"Precio: ${precio:.2f}  |  {texto_stock}",
            font=ctk.CTkFont(size=12),
            text_color=color_stock,
            anchor="w"
        )
        self.lbl_subtitulo.pack(fill="x", pady=(3, 0))

        # Botones de accion
        self.btn_editar = ctk.CTkButton(
            self.contenedor_acciones,
            text="Editar",
            width=70,
            height=28,
            fg_color=COLORES["primario"],
            hover_color=COLORES["hover"],
            command=lambda: on_editar(producto)
        )
        self.btn_editar.pack(side="top", pady=2)

        self.btn_eliminar = ctk.CTkButton(
            self.contenedor_acciones,
            text="Borrar",
            width=70,
            height=28,
            fg_color=COLORES["peligro"],
            hover_color="#8e0000",
            command=lambda: on_eliminar(producto["id"])
        )
        self.btn_eliminar.pack(side="bottom", pady=2)


class TarjetaCliente(TarjetaBase):
    # Renderiza la informacion de un cliente con indicador visual de estado

    def __init__(self, parent, cliente: dict, on_editar, on_eliminar, **kwargs):
        super().__init__(parent, **kwargs)

        es_activo = cliente.get("estado", "activo") == "activo"
        color_estado = COLORES["exito"] if es_activo else COLORES["alerta"]
        texto_estado = "ACTIVO" if es_activo else "INACTIVO"

        razon_social = cliente.get("razon_social", "")
        cuit = cliente.get("cuit", "")
        email = cliente.get("email") or "Sin email"
        telefono = cliente.get("telefono") or "Sin telefono"

        # Titulo y razon social
        self.lbl_titulo = ctk.CTkLabel(
            self.contenedor_info,
            text=f"#{cliente['id']} {razon_social}",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w"
        )
        self.lbl_titulo.pack(fill="x")

        # Datos de contacto y CUIT
        self.lbl_detalle = ctk.CTkLabel(
            self.contenedor_info,
            text=f"CUIT: {cuit} | Tel: {telefono} | {email}",
            font=ctk.CTkFont(size=12),
            text_color=COLORES["texto_atenuado"],
            anchor="w"
        )
        self.lbl_detalle.pack(fill="x", pady=(2, 0))

        # Badge de estado
        self.lbl_estado = ctk.CTkLabel(
            self.contenedor_info,
            text=f"Estado: {texto_estado}",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=color_estado,
            anchor="w"
        )
        self.lbl_estado.pack(fill="x", pady=(2, 0))

        # Botones de accion
        self.btn_editar = ctk.CTkButton(
            self.contenedor_acciones,
            text="Editar",
            width=70,
            height=28,
            fg_color=COLORES["primario"],
            hover_color=COLORES["hover"],
            command=lambda: on_editar(cliente)
        )
        self.btn_editar.pack(side="top", pady=2)

        self.btn_eliminar = ctk.CTkButton(
            self.contenedor_acciones,
            text="Borrar",
            width=70,
            height=28,
            fg_color=COLORES["peligro"],
            hover_color="#8e0000",
            command=lambda: on_eliminar(cliente["id"])
        )
        self.btn_eliminar.pack(side="bottom", pady=2)
