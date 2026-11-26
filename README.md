# Trabajo Integrador - Gestión de Distribuidora

Sistema integral para la gestión mayorista de pedidos, clientes y catálogo de productos con arquitectura en capas (MVC en backend con FastAPI y diseño modular en frontend con CustomTkinter).

Desarrollado para el curso Python Intermedio - Tecno3F.

## Requisitos previos
- Python 3.10 o superior (recomendado Python 3.13)
- Git

## Instalación y Configuración del Entorno

1. Clonar el repositorio:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd final
   ```

2. Crear y activar el entorno virtual:
   - **Windows:**
     ```bash
     python -m venv .venv
     .\.venv\Scripts\activate
     ```
   - **Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Ejecución del Proyecto

El sistema se compone de un servidor API REST y una interfaz gráfica de escritorio. Se ejecutan en terminales separadas con el entorno virtual activado:

1. **Terminal 1 - Iniciar Backend (FastAPI):**
   ```bash
   python main.py
   ```
   *Documentación interactiva disponible en:* [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

2. **Terminal 2 - Iniciar Frontend (CustomTkinter):**
   ```bash
   python run_gui.py
   ```
