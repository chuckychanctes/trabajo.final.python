import customtkinter as ctk
from frontend.views.vista_base import VistaBase
from frontend.components.forms import FormularioProducto
from frontend.components.cards import TarjetaProducto
from frontend.services.servicio_producto import ServicioProducto
from frontend.config import COLORES


class VistaProductos(VistaBase):
    # Pantalla ABM de productos: formulario a la izquierda y listado a la derecha

    def __init__(self, parent, controlador_app, **kwargs):
        super().__init__(parent, controlador_app, **kwargs)

        # Distribucion 1:2 en columnas
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=2)

        # Formulario a la izquierda
        self.formulario = FormularioProducto(
            self,
            on_guardar=self._guardar_producto,
            on_cancelar=self.refresh
        )
        self.formulario.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)

        # Contenedor de listado a la derecha
        self.panel_derecho = ctk.CTkFrame(self)
        self.panel_derecho.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.panel_derecho.grid_rowconfigure(1, weight=1)
        self.panel_derecho.grid_columnconfigure(0, weight=1)

        # Cabecera de listado
        self.lbl_cabecera = ctk.CTkLabel(
            self.panel_derecho,
            text="Catalogo de Productos",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        self.lbl_cabecera.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))

        # Mensaje de estado / error
        self.lbl_mensaje = ctk.CTkLabel(
            self.panel_derecho,
            text="",
            font=ctk.CTkFont(size=12),
            anchor="w"
        )
        self.lbl_mensaje.grid(row=0, column=0, sticky="e", padx=15, pady=(15, 5))

        # Lista desplazable de tarjetas
        self.scroll_tarjetas = ctk.CTkScrollableFrame(self.panel_derecho)
        self.scroll_tarjetas.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))

    def refresh(self):
        # Sincroniza el listado de productos llamando a la API
        for widget in self.scroll_tarjetas.winfo_children():
            widget.destroy()

        ok, respuesta = ServicioProducto.listar()
        if ok:
            self.lbl_mensaje.configure(text=f"{len(respuesta)} productos cargados", text_color=COLORES["texto_atenuado"])
            for prod in respuesta:
                tarjeta = TarjetaProducto(
                    self.scroll_tarjetas,
                    producto=prod,
                    on_editar=self.formulario.cargar_datos,
                    on_eliminar=self._eliminar_producto
                )
                tarjeta.pack(fill="x", padx=5, pady=5)
        else:
            self.lbl_mensaje.configure(text=f"Error: {respuesta}", text_color=COLORES["peligro"])

    def _guardar_producto(self, id_edicion, datos):
        if id_edicion is None:
            ok, resp = ServicioProducto.crear(datos)
        else:
            ok, resp = ServicioProducto.actualizar(id_edicion, datos)

        if ok:
            self.formulario.limpiar()
            self.refresh()
            self.lbl_mensaje.configure(text="Producto guardado con exito.", text_color=COLORES["exito"])
        else:
            self.formulario.lbl_error.configure(text=str(resp))

    def _eliminar_producto(self, producto_id):
        ok, mensaje = ServicioProducto.eliminar(producto_id)
        if ok:
            self.formulario.limpiar()
            self.refresh()
            self.lbl_mensaje.configure(text=str(mensaje), text_color=COLORES["exito"])
        else:
            self.lbl_mensaje.configure(text=f"No se pudo borrar: {mensaje}", text_color=COLORES["peligro"])
