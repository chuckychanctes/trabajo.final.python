import customtkinter as ctk
from frontend.views.vista_base import VistaBase
from frontend.services.servicio_pedido import ServicioPedido
from frontend.config import COLORES


class VistaHistorial(VistaBase):
    # Pantalla que lista los pedidos registrados con su desglose transaccional

    def __init__(self, parent, controlador_app, **kwargs):
        super().__init__(parent, controlador_app, **kwargs)

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Barra superior con titulo y boton de refresco manual
        self.panel_superior = ctk.CTkFrame(self, fg_color="transparent")
        self.panel_superior.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 10))
        self.panel_superior.grid_columnconfigure(0, weight=1)

        self.lbl_titulo = ctk.CTkLabel(
            self.panel_superior,
            text="Historial de Pedidos Realizados",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w"
        )
        self.lbl_titulo.grid(row=0, column=0, sticky="w")

        self.btn_refrescar = ctk.CTkButton(
            self.panel_superior,
            text="Actualizar",
            width=90,
            command=self.refresh
        )
        self.btn_refrescar.grid(row=0, column=1, sticky="e")

        self.lbl_mensaje = ctk.CTkLabel(
            self.panel_superior,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORES["texto_atenuado"]
        )
        self.lbl_mensaje.grid(row=1, column=0, columnspan=2, sticky="w", pady=(5, 0))

        # Contenedor desplazable de tarjetas de pedidos
        self.scroll_pedidos = ctk.CTkScrollableFrame(self)
        self.scroll_pedidos.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15))
        self.scroll_pedidos.grid_columnconfigure(0, weight=1)

    def refresh(self):
        # Consulta la API y reconstruye el listado de pedidos
        for widget in self.scroll_pedidos.winfo_children():
            widget.destroy()

        ok, respuesta = ServicioPedido.listar()
        if not ok:
            self.lbl_mensaje.configure(text=f"Error al cargar pedidos: {respuesta}", text_color=COLORES["peligro"])
            return

        pedidos = respuesta
        if not pedidos:
            self.lbl_mensaje.configure(text="No se registran pedidos todavia.", text_color=COLORES["texto_atenuado"])
            lbl_vacio = ctk.CTkLabel(
                self.scroll_pedidos,
                text="Aun no se ha registrado ningun pedido en el sistema.",
                font=ctk.CTkFont(size=14),
                text_color=COLORES["texto_atenuado"]
            )
            lbl_vacio.pack(pady=40)
            return

        self.lbl_mensaje.configure(text=f"Total: {len(pedidos)} pedidos registrados.", text_color=COLORES["texto_atenuado"])

        for ped in pedidos:
            self._crear_tarjeta_pedido(ped)

    def _crear_tarjeta_pedido(self, ped: dict):
        frame_pedido = ctk.CTkFrame(
            self.scroll_pedidos,
            corner_radius=8,
            border_width=1,
            border_color=COLORES["borde"],
            fg_color=COLORES["fondo_tarjeta"]
        )
        frame_pedido.pack(fill="x", padx=5, pady=6)
        frame_pedido.grid_columnconfigure(0, weight=1)

        # Encabezado: Pedido #ID y Total
        frame_encabezado = ctk.CTkFrame(frame_pedido, fg_color="transparent")
        frame_encabezado.pack(fill="x", padx=12, pady=(10, 4))
        frame_encabezado.grid_columnconfigure(0, weight=1)

        lbl_id = ctk.CTkLabel(
            frame_encabezado,
            text=f"Pedido #{ped['id']} - {ped.get('razon_social', 'Cliente Desconocido')}",
            font=ctk.CTkFont(size=15, weight="bold"),
            anchor="w"
        )
        lbl_id.grid(row=0, column=0, sticky="w")

        lbl_total = ctk.CTkLabel(
            frame_encabezado,
            text=f"Total: ${ped['total']:.2f}",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORES["exito"]
        )
        lbl_total.grid(row=0, column=1, sticky="e")

        # Subtitulo: Fecha y CUIT
        fecha_str = ped.get("fecha", "")
        cuit_str = ped.get("cuit", "")
        lbl_sub = ctk.CTkLabel(
            frame_pedido,
            text=f"Fecha: {fecha_str} | CUIT Cliente: {cuit_str}",
            font=ctk.CTkFont(size=12),
            text_color=COLORES["texto_atenuado"],
            anchor="w"
        )
        lbl_sub.pack(fill="x", padx=12, pady=(0, 6))

        # Boton / contenedor expandible de renglones
        contenedor_detalles = ctk.CTkFrame(frame_pedido, fg_color="#222222", corner_radius=6)
        btn_ver_detalle = ctk.CTkButton(
            frame_pedido,
            text="Ver Detalle",
            height=26,
            width=90,
            fg_color=COLORES["primario"],
            hover_color=COLORES["hover"],
            command=lambda p_id=ped["id"], cont=contenedor_detalles: self._alternar_detalle(p_id, cont)
        )
        btn_ver_detalle.pack(padx=12, pady=(0, 10), anchor="w")

    def _alternar_detalle(self, pedido_id: int, contenedor: ctk.CTkFrame):
        # Si ya esta visible, lo oculta
        if contenedor.winfo_ismapped():
            contenedor.pack_forget()
            return

        # Limpiar y consultar a la API los detalles especificos
        for widget in contenedor.winfo_children():
            widget.destroy()

        ok, respuesta = ServicioPedido.obtener_por_id(pedido_id)
        if not ok:
            lbl_err = ctk.CTkLabel(contenedor, text="No se pudo cargar el detalle.", text_color=COLORES["peligro"])
            lbl_err.pack(padx=10, pady=5)
            contenedor.pack(fill="x", padx=12, pady=(0, 10))
            return

        detalles = respuesta.get("detalles", [])
        for det in detalles:
            desc = f"• {det.get('nombre_producto', 'Prod. #' + str(det['producto_id']))}  |  {det['cantidad']} u. x ${det['precio_unitario']:.2f}"
            if det.get("descuento_porcentaje", 0) > 0:
                desc += f"  (-{det['descuento_porcentaje']:.0f}%)"
            desc += f"  =  ${det['subtotal']:.2f}"

            lbl_renglon = ctk.CTkLabel(
                contenedor,
                text=desc,
                font=ctk.CTkFont(size=12),
                anchor="w"
            )
            lbl_renglon.pack(fill="x", padx=10, pady=3)

        contenedor.pack(fill="x", padx=12, pady=(0, 10))
