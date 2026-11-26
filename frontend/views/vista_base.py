import customtkinter as ctk


class VistaBase(ctk.CTkFrame):
    # Clase base para todas las pantallas de la interfaz

    def __init__(self, parent, controlador_app, **kwargs):
        super().__init__(parent, **kwargs)
        self.controlador_app = controlador_app

    def refresh(self):
        # Metodo polimorfico para refrescar datos al navegar a la solapa
        pass
