import customtkinter as ctk
from frontend.config import COLORES


class Sidebar(ctk.CTkFrame):
    # Barra lateral de navegacion fija

    def __init__(self, parent, cambiar_vista_callback, **kwargs):
        super().__init__(parent, width=200, corner_radius=0, **kwargs)
        self.cambiar_vista_callback = cambiar_vista_callback
        self.botones = {}

        # Titulo de la aplicacion
        self.etiqueta_titulo = ctk.CTkLabel(
            self,
            text="Distribuidora\nMayorista",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.etiqueta_titulo.pack(padx=20, pady=(25, 20))

        # Definicion de secciones
        secciones = [
            ("nuevo_pedido", "Nuevo Pedido"),
            ("productos", "Productos"),
            ("clientes", "Clientes"),
            ("historial", "Historial")
        ]

        for clave, texto in secciones:
            btn = ctk.CTkButton(
                self,
                text=texto,
                height=40,
                corner_radius=6,
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=COLORES["hover"],
                anchor="w",
                font=ctk.CTkFont(size=14),
                command=lambda k=clave: self.cambiar_vista_callback(k)
            )
            btn.pack(fill="x", padx=15, pady=6)
            self.botones[clave] = btn

        # Espaciador inferior
        self.espaciador = ctk.CTkLabel(self, text="")
        self.espaciador.pack(expand=True, fill="both")

        # Version o pie
        self.etiqueta_version = ctk.CTkLabel(
            self,
            text="v1.0.0 - Tecno3F",
            font=ctk.CTkFont(size=11),
            text_color=COLORES["texto_atenuado"]
        )
        self.etiqueta_version.pack(side="bottom", pady=15)

    def marcar_activo(self, nombre_activo: str):
        # Resalta el boton de la pantalla seleccionada
        for clave, boton in self.botones.items():
            if clave == nombre_activo:
                boton.configure(fg_color=COLORES["primario"], text_color="#ffffff")
            else:
                boton.configure(fg_color="transparent", text_color=("gray10", "gray90"))
