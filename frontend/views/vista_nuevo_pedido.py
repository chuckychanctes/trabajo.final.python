import customtkinter as ctk
from frontend.views.vista_base import VistaBase
from frontend.services.carrito import Carrito
from frontend.services.servicio_cliente import ServicioCliente
from frontend.services.servicio_producto import ServicioProducto
from frontend.services.servicio_pedido import ServicioPedido
from frontend.config import COLORES


class VistaNuevoPedido(VistaBase):
    # Pantalla central de la aplicacion que resuelve los Requerimientos A y B de la Pauta Desafio

    def __init__(self, parent, controlador_app, **kwargs):
        super().__init__(parent, controlador_app, **kwargs)

        self.carrito = Carrito()
        self.cliente_fijado = None
        self.producto_fijado = None

        # Distribucion 1:1 en columnas (Izquierda: Cliente y Busqueda Producto; Derecha: Carrito)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ==========================================
        # PANEL IZQUIERDO: SELECCION DE CLIENTE Y PRODUCTO
        # ==========================================
        self.panel_izquierdo = ctk.CTkScrollableFrame(self)
        self.panel_izquierdo.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        self.panel_izquierdo.grid_columnconfigure(0, weight=1)

        # --- SECCION CLIENTE (REQUERIMIENTO A) ---
        self.lbl_sec_cliente = ctk.CTkLabel(
            self.panel_izquierdo,
            text="1. Identificacion del Cliente",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        self.lbl_sec_cliente.pack(fill="x", padx=10, pady=(10, 5))

        self.frame_busq_cliente = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        self.frame_busq_cliente.pack(fill="x", padx=10, pady=5)
        self.frame_busq_cliente.grid_columnconfigure(0, weight=1)

        self.entry_cuit = ctk.CTkEntry(self.frame_busq_cliente, placeholder_text="Ingresar CUIT (11 digitos)")
        self.entry_cuit.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry_cuit.bind("<Return>", lambda event: self._buscar_cliente())

        self.btn_buscar_cliente = ctk.CTkButton(
            self.frame_busq_cliente,
            text="Buscar",
            width=80,
            command=self._buscar_cliente
        )
        self.btn_buscar_cliente.grid(row=0, column=1)

        # Estado / Advertencia del Cliente
        self.lbl_estado_cliente = ctk.CTkLabel(
            self.panel_izquierdo,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            wraplength=380,
            anchor="w"
        )
        self.lbl_estado_cliente.pack(fill="x", padx=10, pady=(0, 5))

        self.btn_quitar_cliente = ctk.CTkButton(
            self.panel_izquierdo,
            text="Cambiar Cliente",
            height=24,
            width=110,
            fg_color=COLORES["cancelar"],
            hover_color="#37474f",
            command=self._quitar_cliente
        )

        # Separador visual
        ctk.CTkFrame(self.panel_izquierdo, height=2, fg_color=COLORES["borde"]).pack(fill="x", padx=10, pady=15)

        # --- SECCION PRODUCTO (REQUERIMIENTO B) ---
        self.lbl_sec_producto = ctk.CTkLabel(
            self.panel_izquierdo,
            text="2. Busqueda de Productos",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w"
        )
        self.lbl_sec_producto.pack(fill="x", padx=10, pady=(5, 5))

        self.frame_busq_prod = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        self.frame_busq_prod.pack(fill="x", padx=10, pady=5)
        self.frame_busq_prod.grid_columnconfigure(0, weight=1)

        self.entry_prod = ctk.CTkEntry(self.frame_busq_prod, placeholder_text="Buscar por nombre (ej: Yerba)")
        self.entry_prod.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.entry_prod.bind("<Return>", lambda event: self._buscar_producto())

        self.btn_buscar_prod = ctk.CTkButton(
            self.frame_busq_prod,
            text="Buscar",
            width=80,
            command=self._buscar_producto
        )
        self.btn_buscar_prod.grid(row=0, column=1)

        # Contenedor para listado cuando hay multiples resultados
        self.frame_resultados_prod = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        self.frame_resultados_prod.pack(fill="x", padx=10, pady=5)

        # Etiqueta de producto fijado
        self.lbl_producto_fijado = ctk.CTkLabel(
            self.panel_izquierdo,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            wraplength=380,
            anchor="w"
        )
        self.lbl_producto_fijado.pack(fill="x", padx=10, pady=(5, 5))

        # Renglon de Cantidad y Agregar
        self.frame_agregar = ctk.CTkFrame(self.panel_izquierdo, fg_color="transparent")
        self.frame_agregar.pack(fill="x", padx=10, pady=10)
        self.frame_agregar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(self.frame_agregar, text="Cantidad:").grid(row=0, column=0, padx=(0, 5))
        self.entry_cantidad = ctk.CTkEntry(self.frame_agregar, width=80, state="disabled")
        self.entry_cantidad.grid(row=0, column=1, sticky="w", padx=(0, 10))
        self.entry_cantidad.bind("<Return>", lambda event: self._agregar_al_carrito())

        self.btn_agregar_item = ctk.CTkButton(
            self.frame_agregar,
            text="Agregar al Carrito",
            state="disabled",
            fg_color=COLORES["primario"],
            hover_color=COLORES["hover"],
            command=self._agregar_al_carrito
        )
        self.btn_agregar_item.grid(row=0, column=2)

        self.lbl_error_agregar = ctk.CTkLabel(
            self.panel_izquierdo,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORES["peligro"],
            wraplength=380,
            anchor="w"
        )
        self.lbl_error_agregar.pack(fill="x", padx=10, pady=(0, 5))

        # ==========================================
        # PANEL DERECHO: DETALLE DEL CARRITO Y TOTALES
        # ==========================================
        self.panel_derecho = ctk.CTkFrame(self)
        self.panel_derecho.grid(row=0, column=1, sticky="nsew", padx=(5, 10), pady=10)
        self.panel_derecho.grid_rowconfigure(1, weight=1)
        self.panel_derecho.grid_columnconfigure(0, weight=1)

        self.lbl_titulo_carrito = ctk.CTkLabel(
            self.panel_derecho,
            text="Detalle del Pedido Actual",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="w"
        )
        self.lbl_titulo_carrito.grid(row=0, column=0, sticky="ew", padx=15, pady=(15, 5))

        # Scroll de items del carrito
        self.scroll_carrito = ctk.CTkScrollableFrame(self.panel_derecho)
        self.scroll_carrito.grid(row=1, column=0, sticky="nsew", padx=15, pady=5)

        # Panel inferior de resumen y confirmacion
        self.panel_resumen = ctk.CTkFrame(self.panel_derecho, fg_color="transparent")
        self.panel_resumen.grid(row=2, column=0, sticky="ew", padx=15, pady=15)
        self.panel_resumen.grid_columnconfigure(0, weight=1)

        self.lbl_total = ctk.CTkLabel(
            self.panel_resumen,
            text="Total: $0.00",
            font=ctk.CTkFont(size=18, weight="bold"),
            anchor="e"
        )
        self.lbl_total.pack(fill="x", pady=(0, 10))

        self.lbl_resultado_pedido = ctk.CTkLabel(
            self.panel_resumen,
            text="",
            font=ctk.CTkFont(size=13, weight="bold"),
            wraplength=400,
            anchor="center"
        )
        self.lbl_resultado_pedido.pack(fill="x", pady=(0, 10))

        self.btn_confirmar_pedido = ctk.CTkButton(
            self.panel_resumen,
            text="Confirmar y Registrar Pedido",
            height=40,
            state="disabled",
            fg_color=COLORES["exito"],
            hover_color="#1b5e20",
            font=ctk.CTkFont(size=15, weight="bold"),
            command=self._confirmar_pedido
        )
        self.btn_confirmar_pedido.pack(fill="x")

    def refresh(self):
        # Actualiza la vista manteniendo el estado del carrito
        self._actualizar_vista_carrito()

    # ==========================================
    # LOGICA DEL REQUERIMIENTO A (CLIENTES)
    # ==========================================
    def _buscar_cliente(self):
        cuit = self.entry_cuit.get().strip()
        self.lbl_resultado_pedido.configure(text="")

        if not cuit:
            self.lbl_estado_cliente.configure(text="Por favor, ingresa un CUIT.", text_color=COLORES["peligro"])
            return

        ok, respuesta = ServicioCliente.buscar_por_cuit(cuit)
        if ok:
            self.cliente_fijado = respuesta
            es_activo = self.cliente_fijado.get("estado") == "activo"

            if es_activo:
                # Confirmacion visual en verde
                texto = f"✓ Cliente: #{self.cliente_fijado['id']} {self.cliente_fijado['razon_social']} ({self.cliente_fijado['cuit']}) - ACTIVO"
                color = COLORES["exito"]
            else:
                # Alerta y bloqueo por R1
                texto = f"✓ Cliente: #{self.cliente_fijado['id']} {self.cliente_fijado['razon_social']} ({self.cliente_fijado['cuit']}) - INACTIVO (No puede comprar)"
                color = COLORES["alerta"]

            self.lbl_estado_cliente.configure(text=texto, text_color=color)
            self.entry_cuit.configure(state="disabled")
            self.btn_buscar_cliente.configure(state="disabled")
            self.btn_quitar_cliente.pack(after=self.lbl_estado_cliente, pady=(2, 5), anchor="w", padx=10)
        else:
            self.cliente_fijado = None
            self.lbl_estado_cliente.configure(text=f"Advertencia: {respuesta}", text_color=COLORES["peligro"])

        self._evaluar_estado_confirmacion()

    def _quitar_cliente(self):
        self.cliente_fijado = None
        self.entry_cuit.configure(state="normal")
        self.entry_cuit.delete(0, "end")
        self.btn_buscar_cliente.configure(state="normal")
        self.lbl_estado_cliente.configure(text="")
        self.btn_quitar_cliente.pack_forget()
        self._evaluar_estado_confirmacion()

    # ==========================================
    # LOGICA DEL REQUERIMIENTO B (PRODUCTOS)
    # ==========================================
    def _buscar_producto(self):
        nombre = self.entry_prod.get().strip()
        self.lbl_error_agregar.configure(text="")
        self._limpiar_resultados_multiples()

        if not nombre:
            self.lbl_producto_fijado.configure(text="Ingresa un nombre para buscar.", text_color=COLORES["peligro"])
            return

        ok, respuesta = ServicioProducto.buscar_por_nombre(nombre)
        if not ok:
            self.producto_fijado = None
            self.lbl_producto_fijado.configure(text=f"Advertencia: {respuesta}", text_color=COLORES["peligro"])
            self._deshabilitar_campo_cantidad()
            return

        productos = respuesta
        if len(productos) == 1:
            # Un solo resultado: se fija directamente
            self._fijar_producto(productos[0]["id"])
        else:
            # Varios resultados: listado para elegir
            self.producto_fijado = None
            self._deshabilitar_campo_cantidad()
            self.lbl_producto_fijado.configure(
                text=f"Se encontraron {len(productos)} productos. Elegi uno:",
                text_color=COLORES["info"]
            )
            for prod in productos:
                texto_opcion = f"#{prod['id']} {prod['nombre']} (${prod['precio']:.2f}) [Stock: {prod['stock']}]"
                btn_opcion = ctk.CTkButton(
                    self.frame_resultados_prod,
                    text=texto_opcion,
                    anchor="w",
                    height=30,
                    fg_color="#333333",
                    hover_color=COLORES["hover"],
                    command=lambda p_id=prod["id"]: self._fijar_producto(p_id)
                )
                btn_opcion.pack(fill="x", pady=2)

    def _limpiar_resultados_multiples(self):
        for widget in self.frame_resultados_prod.winfo_children():
            widget.destroy()

    def _fijar_producto(self, producto_id: int):
        self._limpiar_resultados_multiples()
        # Vuelve a consultar el producto para asegurar stock en tiempo real
        ok, prod = ServicioProducto.obtener_por_id(producto_id)
        if ok:
            self.producto_fijado = prod
            texto = f"✓ Seleccionado: #{prod['id']} {prod['nombre']} | ${prod['precio']:.2f} (Stock: {prod['stock']})"
            self.lbl_producto_fijado.configure(text=texto, text_color=COLORES["exito"])

            # Habilitar campo cantidad
            self.entry_cantidad.configure(state="normal")
            self.entry_cantidad.delete(0, "end")
            self.entry_cantidad.insert(0, "1")
            self.entry_cantidad.focus()
            self.btn_agregar_item.configure(state="normal")
        else:
            self.lbl_producto_fijado.configure(text="Error al consultar stock del producto.", text_color=COLORES["peligro"])
            self._deshabilitar_campo_cantidad()

    def _deshabilitar_campo_cantidad(self):
        self.entry_cantidad.delete(0, "end")
        self.entry_cantidad.configure(state="disabled")
        self.btn_agregar_item.configure(state="disabled")

    # ==========================================
    # LOGICA DEL CARRITO
    # ==========================================
    def _agregar_al_carrito(self):
        if not self.producto_fijado:
            return

        cant_str = self.entry_cantidad.get().strip()
        try:
            cantidad = int(cant_str)
            if cantidad <= 0:
                self.lbl_error_agregar.configure(text="La cantidad debe ser mayor a 0.")
                return
            if cantidad > 500:
                self.lbl_error_agregar.configure(text="La cantidad maxima permitida por renglon es 500 (R3).")
                return
            if cantidad > self.producto_fijado["stock"]:
                self.lbl_error_agregar.configure(
                    text=f"Stock insuficiente. Disponible: {self.producto_fijado['stock']}."
                )
                return
        except ValueError:
            self.lbl_error_agregar.configure(text="La cantidad debe ser un numero entero valido.")
            return

        agregado = self.carrito.agregar(
            producto_id=self.producto_fijado["id"],
            nombre=self.producto_fijado["nombre"],
            precio=self.producto_fijado["precio"],
            cantidad=cantidad,
            stock_disponible=self.producto_fijado["stock"]
        )

        if not agregado:
            self.lbl_error_agregar.configure(text="El producto ya esta en el carrito (R3).")
            return

        self.lbl_error_agregar.configure(text="")
        self.producto_fijado = None
        self.lbl_producto_fijado.configure(text="")
        self.entry_prod.delete(0, "end")
        self._deshabilitar_campo_cantidad()
        self._actualizar_vista_carrito()

    def _quitar_del_carrito(self, producto_id: int):
        self.carrito.quitar(producto_id)
        self._actualizar_vista_carrito()

    def _actualizar_vista_carrito(self):
        for widget in self.scroll_carrito.winfo_children():
            widget.destroy()

        items = self.carrito.items
        if not items:
            lbl_vacio = ctk.CTkLabel(
                self.scroll_carrito,
                text="El carrito esta vacio.",
                text_color=COLORES["texto_atenuado"],
                font=ctk.CTkFont(size=13)
            )
            lbl_vacio.pack(pady=40)
        else:
            for item in items:
                frame_item = ctk.CTkFrame(self.scroll_carrito, fg_color=COLORES["fondo_tarjeta"], corner_radius=6)
                frame_item.pack(fill="x", pady=4, padx=2)
                frame_item.grid_columnconfigure(0, weight=1)

                desc_texto = f"#{item['producto_id']} {item['nombre']}\n{item['cantidad']} u. x ${item['precio']:.2f}"
                if item["descuento_porcentaje"] > 0:
                    desc_texto += f" (-{item['descuento_porcentaje']:.0f}% desc)"

                lbl_item = ctk.CTkLabel(
                    frame_item,
                    text=desc_texto,
                    font=ctk.CTkFont(size=12),
                    justify="left",
                    anchor="w"
                )
                lbl_item.grid(row=0, column=0, padx=10, pady=8, sticky="w")

                lbl_subt = ctk.CTkLabel(
                    frame_item,
                    text=f"${item['subtotal']:.2f}",
                    font=ctk.CTkFont(size=13, weight="bold")
                )
                lbl_subt.grid(row=0, column=1, padx=10, pady=8)

                btn_del = ctk.CTkButton(
                    frame_item,
                    text="✕",
                    width=28,
                    height=28,
                    fg_color=COLORES["peligro"],
                    hover_color="#8e0000",
                    command=lambda p_id=item["producto_id"]: self._quitar_del_carrito(p_id)
                )
                btn_del.grid(row=0, column=2, padx=(0, 10), pady=8)

        self.lbl_total.configure(text=f"Total: ${self.carrito.total:.2f}")
        self._evaluar_estado_confirmacion()

    def _evaluar_estado_confirmacion(self):
        # Habilita el boton de confirmar si hay cliente fijado activo y carrito con items
        cliente_valido = self.cliente_fijado is not None and self.cliente_fijado.get("estado") == "activo"
        carrito_valido = not self.carrito.esta_vacio()

        if cliente_valido and carrito_valido:
            self.btn_confirmar_pedido.configure(state="normal")
        else:
            self.btn_confirmar_pedido.configure(state="disabled")

    # ==========================================
    # CONFIRMACION TRANSACCIONAL DEL PEDIDO
    # ==========================================
    def _confirmar_pedido(self):
        if not self.cliente_fijado or self.carrito.esta_vacio():
            return

        ok, respuesta = ServicioPedido.crear(
            cliente_id=self.cliente_fijado["id"],
            items=self.carrito.items
        )

        if ok:
            num_pedido = respuesta["id"]
            total = respuesta["total"]
            mensaje = f"✓ ¡Pedido #{num_pedido} registrado con exito! Total: ${total:.2f}"
            self.lbl_resultado_pedido.configure(text=mensaje, text_color=COLORES["exito"])
            self.carrito.vaciar()
            self._actualizar_vista_carrito()
            self._quitar_cliente()
        else:
            # Muestra el detail exacto del backend (ej: falta de stock, etc.)
            self.lbl_resultado_pedido.configure(
                text=f"Error al registrar: {respuesta}",
                text_color=COLORES["peligro"]
            )
