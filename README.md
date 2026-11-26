# Trabajo Integrador - Gestión de Distribuidora

Sistema integral para la gestión mayorista de pedidos, clientes y catálogo de productos con arquitectura en capas (MVC en el backend y diseño modular en el frontend de escritorio).

Proyecto desarrollado para el curso **Python Intermedio - Tecno3F** (Entrega: 04/12/2026).

---

## 1. Descripción del Proyecto

La aplicación resuelve de forma completa la operativa de una distribuidora mayorista comercial, garantizando integridad referencial, transacciones atómicas de compra y una interfaz de usuario reactiva en modo oscuro.

### Pauta Desafío Implementada
- **Requerimiento A (Búsqueda unívoca de Clientes):** En lugar de un selector desplegable, cuenta con un campo `CTkEntry` más botón `Buscar` (activable también mediante la tecla `Enter`) que consulta el endpoint dedicado `GET /clientes/buscar?cuit=...`. Si el cliente existe y está activo, se fija con confirmación visual en verde (`✓ Cliente: #id razón social (CUIT) - ACTIVO`). Si está inactivo, se muestra con alerta visual y se bloquea la confirmación de compras. Si no existe, advierte en pantalla sin romper la aplicación.
- **Requerimiento B (Búsqueda predictiva de Productos y Carrito en Tiempo Real):** En lugar de un desplegable, utiliza un campo de búsqueda por coincidencia parcial (`GET /productos/buscar?nombre=...` con `LIKE %nombre%`). Si hay una sola coincidencia, se fija directamente; si hay varias, despliega un listado interactivo con formato `#id nombre ($precio) [Stock: n]`. Al fijar el producto, se consulta el stock en tiempo real y se habilita el ingreso de cantidad.

---

## 2. Reglas de Negocio Implementadas

- **R1. Bloqueo de Clientes Inactivos:** Un cliente en estado `inactivo` no puede generar pedidos (rechazo con HTTP 400).
- **R2. Descuento por Volumen (POO con Polimorfismo):** Implementado mediante la clase abstracta `ReglaDescuento` (`abc.ABC`) y sus subclases `DescuentoPorVolumen` y `SinDescuento`. De 10 a 49 unidades aplica un 10 % de descuento en el renglón; desde 50 unidades, un 15 %. Los precios se consultan siempre en la base de datos (nunca se confía en lo que envíe el cliente).
- **R3. Restricciones de Renglón:** No se permite repetir el mismo producto en un pedido (validado con `set()` de identificadores) y cada renglón admite un máximo de 500 unidades.
- **R4. Atomicidad e Integridad de Stock:** El stock nunca queda negativo. La creación de cabecera, renglones y descuento de stock ocurren en una única transacción con `try...except`, `conn.rollback()` y un solo `conn.commit()`. Si falla el stock en el segundo ítem, el primero no queda descontado.
- **R5. Protección de Integridad Referencial:** No es posible eliminar clientes ni productos que tengan pedidos asociados (`sqlite3.IntegrityError` traducido a HTTP 400).
- **R6. Alerta de Stock Bajo:** Si `stock <= stock_minimo`, el backend calcula `stock_bajo: True` y la tarjeta del catálogo se resalta con color de alerta.

---

## 3. Estructura del Proyecto

```text
proyecto_tp/
├── .gitignore
├── README.md
├── requirements.txt
├── main.py                       # Servidor Uvicorn y FastAPI lifespan
├── run_gui.py                    # Lanzador de la interfaz de escritorio CustomTkinter
├── lanzador.py                   # (Opcional) Lanzador unificado para PyInstaller
├── app/                          # Backend (Arquitectura MVC)
│   ├── database.py               # Conexión, PRAGMA foreign_keys, row_factory y tablas
│   ├── excepciones.py            # Jerarquía de excepciones de negocio
│   ├── controllers/              # Controladores (lógica de negocio y traducción a HTTP)
│   │   ├── controlador_cliente.py
│   │   ├── controlador_producto.py
│   │   ├── controlador_pedido.py
│   │   └── reglas_descuento.py  # Clases abstractas y polimorfismo (R2)
│   ├── models/                   # Capa SQL desacoplada con sentencias preparadas (?)
│   │   ├── cliente.py
│   │   ├── producto.py
│   │   └── pedido.py
│   ├── routes/                   # Enrutadores APIRouter de FastAPI
│   │   ├── rutas_cliente.py
│   │   ├── rutas_producto.py
│   │   └── rutas_pedido.py
│   └── views/                    # Esquemas de validación Pydantic
│       ├── esquema_cliente.py
│       ├── esquema_producto.py
│       └── esquema_pedido.py
└── frontend/                     # Frontend modular de escritorio
    ├── config.py                 # URLs, colores y geometría
    ├── app.py                    # MainWindow y orquestador de navegación
    ├── components/
    │   ├── cards.py              # Tarjetas heredadas (TarjetaProducto, TarjetaCliente)
    │   ├── forms.py              # Formularios con validación local
    │   └── sidebar.py            # Barra de navegación lateral fija
    ├── services/
    │   ├── decoradores.py        # Decorador @manejar_errores_red (*args, **kwargs)
    │   ├── carrito.py            # Estado del carrito en memoria con lista privada y @property
    │   ├── servicio_cliente.py   # Consumo REST de clientes
    │   ├── servicio_producto.py  # Consumo REST de productos
    │   └── servicio_pedido.py    # Consumo REST de pedidos
    └── views/
        ├── vista_base.py         # Clase base con método refresh()
        ├── vista_nuevo_pedido.py # Requerimientos A y B de la Pauta Desafío
        ├── vista_productos.py    # ABM de productos con alerta de stock (R6)
        ├── vista_clientes.py     # ABM de clientes con validación de CUIT
        └── vista_historial.py    # Listado y detalle expandible de pedidos
```

---

## 4. Requisitos y Configuración del Entorno

- **Python 3.10 o superior** (probado en Python 3.13)
- **Git**

### Pasos de Instalación:

1. **Clonar el repositorio:**
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   cd final
   ```

2. **Crear y activar el entorno virtual:**
   - **En Windows:**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\activate
     ```
   - **En Linux / macOS:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

---

## 5. Ejecución del Sistema

El sistema requiere iniciar el backend (API REST) y luego la interfaz gráfica (GUI) en dos terminales con el entorno virtual activo:

### Terminal 1: Backend (FastAPI + Uvicorn)
```bash
python main.py
```
*Servidor corriendo en:* `http://127.0.0.1:8000`  
*Documentación interactiva Swagger:* [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

### Terminal 2: Frontend (CustomTkinter)
```bash
python run_gui.py
```

---

## 6. Tabla de Endpoints de la API REST

| Método | Ruta | Descripción | Códigos |
| :--- | :--- | :--- | :--- |
| **GET** | `/productos/buscar?nombre=...` | Búsqueda por coincidencia parcial | `200`, `404` |
| **GET** | `/productos` | Listar catálogo completo | `200` |
| **GET** | `/productos/{id}` | Obtener producto por ID (con `stock_bajo`) | `200`, `404` |
| **POST** | `/productos` | Crear nuevo producto | `201`, `400`, `422` |
| **PUT** | `/productos/{id}` | Modificar datos del producto | `200`, `400`, `404` |
| **DELETE**| `/productos/{id}` | Eliminar producto (valida R5) | `200`, `400`, `404` |
| **GET** | `/clientes/buscar?cuit=...` | Búsqueda unívoca por CUIT (Req. A) | `200`, `404` |
| **GET** | `/clientes` | Listar cartera de clientes | `200` |
| **GET** | `/clientes/{id}` | Obtener cliente por ID | `200`, `404` |
| **POST** | `/clientes` | Crear nuevo cliente (valida CUIT y email únicos) | `201`, `400`, `422` |
| **PUT** | `/clientes/{id}` | Modificar cliente | `200`, `400`, `404` |
| **DELETE**| `/clientes/{id}` | Eliminar cliente (valida R5) | `200`, `400`, `404` |
| **POST** | `/pedidos` | Registrar pedido transaccional (R1, R2, R3, R4) | `201`, `400`, `404` |
| **GET** | `/pedidos` | Listar pedidos históricos | `200` |
| **GET** | `/pedidos/{id}` | Obtener cabecera y desglose de renglones | `200`, `404` |
