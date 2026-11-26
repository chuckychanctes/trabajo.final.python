import customtkinter as ctk
from frontend.config import COLORES


class FormularioProducto(ctk.CTkFrame):
    # Formulario para alta y modificacion de productos con validacion local

    def __init__(self, parent, on_guardar, on_cancelar, **kwargs):
        super().__init__(parent, corner_radius=8, **kwargs)
        self.on_guardar = on_guardar
        self.on_cancelar = on_cancelar
        self.id_edicion = None

        self.lbl_titulo = ctk.CTkLabel(
            self,
            text="Nuevo Producto",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_titulo.pack(padx=15, pady=(15, 10), anchor="w")

        # Campo Nombre
        self.lbl_nombre = ctk.CTkLabel(self, text="Nombre del producto:")
        self.lbl_nombre.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_nombre = ctk.CTkEntry(self, placeholder_text="Ej: Fideos 500g")
        self.entry_nombre.pack(padx=15, pady=(0, 8), fill="x")

        # Campo Precio
        self.lbl_precio = ctk.CTkLabel(self, text="Precio unitario ($):")
        self.lbl_precio.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_precio = ctk.CTkEntry(self, placeholder_text="Ej: 1500.00")
        self.entry_precio.pack(padx=15, pady=(0, 8), fill="x")

        # Campo Stock
        self.lbl_stock = ctk.CTkLabel(self, text="Stock actual:")
        self.lbl_stock.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_stock = ctk.CTkEntry(self, placeholder_text="Ej: 50")
        self.entry_stock.pack(padx=15, pady=(0, 8), fill="x")

        # Campo Stock Minimo
        self.lbl_minimo = ctk.CTkLabel(self, text="Stock minimo (alerta):")
        self.lbl_minimo.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_minimo = ctk.CTkEntry(self, placeholder_text="Por defecto 5")
        self.entry_minimo.pack(padx=15, pady=(0, 10), fill="x")

        # Mensaje de error/alerta local
        self.lbl_error = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORES["peligro"],
            wraplength=220
        )
        self.lbl_error.pack(padx=15, pady=(0, 10))

        # Botones Guardar y Cancelar
        self.btn_guardar = ctk.CTkButton(
            self,
            text="Guardar",
            fg_color=COLORES["exito"],
            hover_color="#1b5e20",
            command=self._validar_y_enviar
        )
        self.btn_guardar.pack(padx=15, pady=4, fill="x")

        self.btn_cancelar = ctk.CTkButton(
            self,
            text="Limpiar / Cancelar",
            fg_color=COLORES["cancelar"],
            hover_color="#37474f",
            command=self.limpiar
        )
        self.btn_cancelar.pack(padx=15, pady=(4, 15), fill="x")

    def _validar_y_enviar(self):
        nombre = self.entry_nombre.get().strip()
        precio_str = self.entry_precio.get().strip()
        stock_str = self.entry_stock.get().strip()
        minimo_str = self.entry_minimo.get().strip()

        if not nombre:
            self.lbl_error.configure(text="El nombre es obligatorio.")
            return

        try:
            precio = float(precio_str)
            if precio <= 0:
                self.lbl_error.configure(text="El precio debe ser mayor a 0.")
                return
        except ValueError:
            self.lbl_error.configure(text="El precio debe ser un numero valido.")
            return

        try:
            stock = int(stock_str)
            if stock < 0:
                self.lbl_error.configure(text="El stock debe ser mayor o igual a 0.")
                return
        except ValueError:
            self.lbl_error.configure(text="El stock debe ser un entero.")
            return

        stock_minimo = 5
        if minimo_str:
            try:
                stock_minimo = int(minimo_str)
                if stock_minimo < 0:
                    self.lbl_error.configure(text="El minimo no puede ser negativo.")
                    return
            except ValueError:
                self.lbl_error.configure(text="El minimo debe ser un entero.")
                return

        self.lbl_error.configure(text="")
        datos = {
            "nombre": nombre,
            "precio": precio,
            "stock": stock,
            "stock_minimo": stock_minimo
        }
        self.on_guardar(self.id_edicion, datos)

    def cargar_datos(self, producto: dict):
        # Configura el formulario en modo edicion
        self.id_edicion = producto["id"]
        self.lbl_titulo.configure(text=f"Editar Producto #{producto['id']}")
        self.entry_nombre.delete(0, "end")
        self.entry_nombre.insert(0, producto["nombre"])
        self.entry_precio.delete(0, "end")
        self.entry_precio.insert(0, str(producto["precio"]))
        self.entry_stock.delete(0, "end")
        self.entry_stock.insert(0, str(producto["stock"]))
        self.entry_minimo.delete(0, "end")
        self.entry_minimo.insert(0, str(producto["stock_minimo"]))
        self.lbl_error.configure(text="")

    def limpiar(self):
        self.id_edicion = None
        self.lbl_titulo.configure(text="Nuevo Producto")
        self.entry_nombre.delete(0, "end")
        self.entry_precio.delete(0, "end")
        self.entry_stock.delete(0, "end")
        self.entry_minimo.delete(0, "end")
        self.lbl_error.configure(text="")
        if self.on_cancelar:
            self.on_cancelar()


class FormularioCliente(ctk.CTkFrame):
    # Formulario para alta y modificacion de clientes con validacion local

    def __init__(self, parent, on_guardar, on_cancelar, **kwargs):
        super().__init__(parent, corner_radius=8, **kwargs)
        self.on_guardar = on_guardar
        self.on_cancelar = on_cancelar
        self.id_edicion = None

        self.lbl_titulo = ctk.CTkLabel(
            self,
            text="Nuevo Cliente",
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.lbl_titulo.pack(padx=15, pady=(15, 10), anchor="w")

        # Campo Razon Social
        self.lbl_razon = ctk.CTkLabel(self, text="Razon Social:")
        self.lbl_razon.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_razon = ctk.CTkEntry(self, placeholder_text="Ej: Almacen San Martin")
        self.entry_razon.pack(padx=15, pady=(0, 8), fill="x")

        # Campo CUIT
        self.lbl_cuit = ctk.CTkLabel(self, text="CUIT (11 digitos):")
        self.lbl_cuit.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_cuit = ctk.CTkEntry(self, placeholder_text="Ej: 20304050607")
        self.entry_cuit.pack(padx=15, pady=(0, 8), fill="x")

        # Campo Email
        self.lbl_email = ctk.CTkLabel(self, text="Email:")
        self.lbl_email.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_email = ctk.CTkEntry(self, placeholder_text="contacto@comercio.com")
        self.entry_email.pack(padx=15, pady=(0, 8), fill="x")

        # Campo Telefono
        self.lbl_telefono = ctk.CTkLabel(self, text="Telefono:")
        self.lbl_telefono.pack(padx=15, pady=(5, 0), anchor="w")
        self.entry_telefono = ctk.CTkEntry(self, placeholder_text="1122334455")
        self.entry_telefono.pack(padx=15, pady=(0, 8), fill="x")

        # Campo Estado (Activo / Inactivo)
        self.lbl_estado = ctk.CTkLabel(self, text="Estado:")
        self.lbl_estado.pack(padx=15, pady=(5, 0), anchor="w")
        self.seg_estado = ctk.CTkSegmentedButton(self, values=["activo", "inactivo"])
        self.seg_estado.set("activo")
        self.seg_estado.pack(padx=15, pady=(0, 10), fill="x")

        # Mensaje de error
        self.lbl_error = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORES["peligro"],
            wraplength=220
        )
        self.lbl_error.pack(padx=15, pady=(0, 10))

        # Botones
        self.btn_guardar = ctk.CTkButton(
            self,
            text="Guardar",
            fg_color=COLORES["exito"],
            hover_color="#1b5e20",
            command=self._validar_y_enviar
        )
        self.btn_guardar.pack(padx=15, pady=4, fill="x")

        self.btn_cancelar = ctk.CTkButton(
            self,
            text="Limpiar / Cancelar",
            fg_color=COLORES["cancelar"],
            hover_color="#37474f",
            command=self.limpiar
        )
        self.btn_cancelar.pack(padx=15, pady=(4, 15), fill="x")

    def _validar_y_enviar(self):
        razon = self.entry_razon.get().strip()
        cuit = self.entry_cuit.get().strip()
        email = self.entry_email.get().strip() or None
        telefono = self.entry_telefono.get().strip() or None
        estado = self.seg_estado.get()

        if not razon:
            self.lbl_error.configure(text="La razon social es obligatoria.")
            return

        if not cuit.isdigit() or len(cuit) != 11:
            self.lbl_error.configure(text="El CUIT debe tener exactamente 11 digitos numericos.")
            return

        self.lbl_error.configure(text="")
        datos = {
            "razon_social": razon,
            "cuit": cuit,
            "email": email,
            "telefono": telefono,
            "estado": estado
        }
        self.on_guardar(self.id_edicion, datos)

    def cargar_datos(self, cliente: dict):
        self.id_edicion = cliente["id"]
        self.lbl_titulo.configure(text=f"Editar Cliente #{cliente['id']}")
        self.entry_razon.delete(0, "end")
        self.entry_razon.insert(0, cliente["razon_social"])
        self.entry_cuit.delete(0, "end")
        self.entry_cuit.insert(0, cliente["cuit"])
        self.entry_email.delete(0, "end")
        if cliente.get("email"):
            self.entry_email.insert(0, cliente["email"])
        self.entry_telefono.delete(0, "end")
        if cliente.get("telefono"):
            self.entry_telefono.insert(0, cliente["telefono"])
        self.seg_estado.set(cliente.get("estado", "activo"))
        self.lbl_error.configure(text="")

    def limpiar(self):
        self.id_edicion = None
        self.lbl_titulo.configure(text="Nuevo Cliente")
        self.entry_razon.delete(0, "end")
        self.entry_cuit.delete(0, "end")
        self.entry_email.delete(0, "end")
        self.entry_telefono.delete(0, "end")
        self.seg_estado.set("activo")
        self.lbl_error.configure(text="")
        if self.on_cancelar:
            self.on_cancelar()
