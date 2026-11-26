import customtkinter as ctk
from frontend.config import (
    VENTANA_TITULO,
    VENTANA_ANCHO,
    VENTANA_ALTO,
    VENTANA_MIN_ANCHO,
    VENTANA_MIN_ALTO,
    MODO_APARIENCIA,
    TEMA_COLOR
)
from frontend.components.sidebar import Sidebar
from frontend.views.vista_base import VistaBase
from frontend.views.vista_productos import VistaProductos
from frontend.views.vista_clientes import VistaClientes
from frontend.views.vista_nuevo_pedido import VistaNuevoPedido


class MainWindow(ctk.CTk):
    # Ventana principal y orquestador del frontend

    def __init__(self):
        super().__init__()

        # Configuracion de apariencia y ventana
        ctk.set_appearance_mode(MODO_APARIENCIA)
        ctk.set_default_color_theme(TEMA_COLOR)

        self.title(VENTANA_TITULO)
        self.geometry(f"{VENTANA_ANCHO}x{VENTANA_ALTO}")
        self.minsize(VENTANA_MIN_ANCHO, VENTANA_MIN_ALTO)

        # Configuracion de distribucion con grilla (columna 0 fija, columna 1 expandible)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=0)
        self.grid_columnconfigure(1, weight=1)

        # Barra lateral fija
        self.sidebar = Sidebar(self, cambiar_vista_callback=self.mostrar_vista)
        self.sidebar.grid(row=0, column=0, sticky="nsew")

        # Contenedor principal de pantallas
        self.contenedor_vistas = ctk.CTkFrame(self, corner_radius=0)
        self.contenedor_vistas.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.contenedor_vistas.grid_rowconfigure(0, weight=1)
        self.contenedor_vistas.grid_columnconfigure(0, weight=1)

        # Diccionario de vistas montadas
        self.vistas = {}
        self._inicializar_vistas()

        # Mostrar pantalla inicial por defecto: Nuevo Pedido (centro del desafío)
        self.mostrar_vista("nuevo_pedido")

    def _inicializar_vistas(self):
        # Vistas completas de las etapas 8 y 9
        self.vistas["nuevo_pedido"] = VistaNuevoPedido(self.contenedor_vistas, self)
        self.vistas["productos"] = VistaProductos(self.contenedor_vistas, self)
        self.vistas["clientes"] = VistaClientes(self.contenedor_vistas, self)

        # Vista placeholder para la etapa 10 (Historial)
        frame = VistaBase(self.contenedor_vistas, self)
        lbl = ctk.CTkLabel(
            frame,
            text="Historial de Pedidos Realizados",
            font=ctk.CTkFont(size=20, weight="bold")
        )
        lbl.pack(padx=20, pady=30)
        self.vistas["historial"] = frame

    def mostrar_vista(self, nombre: str):
        # Desmonta todas las vistas con pack_forget y empaqueta la elegida
        for vista in self.vistas.values():
            vista.pack_forget()

        vista_elegida = self.vistas.get(nombre)
        if vista_elegida:
            self.sidebar.marcar_activo(nombre)
            vista_elegida.pack(fill="both", expand=True)
            vista_elegida.refresh()
