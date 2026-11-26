import sqlite3
from typing import Generator

RUTA_DB = "distribuidora.db"


def obtener_conexion() -> Generator[sqlite3.Connection, None, None]:
    # Generador de conexion para usar como dependencia en FastAPI
    conexion = None
    try:
        conexion = sqlite3.connect(RUTA_DB, check_same_thread=False)
        conexion.execute("PRAGMA foreign_keys = ON;")
        conexion.row_factory = sqlite3.Row
        yield conexion
    except sqlite3.Error as e:
        print(f"Error al conectar con la base de datos: {e}")
        raise
    finally:
        if conexion:
            conexion.close()


def crear_tablas():
    # Crea las cuatro tablas normalizadas con claves foraneas y restricciones CHECK
    try:
        with sqlite3.connect(RUTA_DB) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cursor = conn.cursor()

            # Tabla clientes
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                razon_social TEXT NOT NULL,
                cuit TEXT NOT NULL UNIQUE,
                email TEXT UNIQUE,
                telefono TEXT,
                estado TEXT NOT NULL DEFAULT 'activo' CHECK(estado IN ('activo', 'inactivo'))
            );
            """)

            # Tabla productos
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS productos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL,
                precio REAL NOT NULL CHECK(precio > 0),
                stock INTEGER NOT NULL CHECK(stock >= 0),
                stock_minimo INTEGER NOT NULL DEFAULT 5 CHECK(stock_minimo >= 0)
            );
            """)

            # Tabla pedidos (cabecera)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS pedidos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                fecha TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
                total REAL NOT NULL CHECK(total >= 0),
                FOREIGN KEY (cliente_id) REFERENCES clientes(id)
            );
            """)

            # Tabla detalle_pedido (relacion N a M transaccional)
            cursor.execute("""
            CREATE TABLE IF NOT EXISTS detalle_pedido (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                pedido_id INTEGER NOT NULL,
                producto_id INTEGER NOT NULL,
                cantidad INTEGER NOT NULL CHECK(cantidad > 0),
                precio_unitario REAL NOT NULL CHECK(precio_unitario > 0),
                descuento_porcentaje REAL NOT NULL DEFAULT 0.0 CHECK(descuento_porcentaje >= 0),
                subtotal REAL NOT NULL CHECK(subtotal >= 0),
                FOREIGN KEY (pedido_id) REFERENCES pedidos(id) ON DELETE CASCADE,
                FOREIGN KEY (producto_id) REFERENCES productos(id)
            );
            """)

            conn.commit()
            print("Tablas verificadas y creadas correctamente.")
    except sqlite3.Error as e:
        print(f"Error al crear las tablas: {e}")
        raise


def cargar_datos_iniciales():
    # Carga datos de prueba solo si las tablas se encuentran vacias
    try:
        with sqlite3.connect(RUTA_DB) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            cursor = conn.cursor()

            # Verificar si ya existen clientes
            cursor.execute("SELECT COUNT(*) FROM clientes;")
            cantidad_clientes = cursor.fetchone()[0]

            if cantidad_clientes == 0:
                clientes_iniciales = [
                    ("Distribuidora Norte SRL", "30712345678", "contacto@distnorte.com", "1145678901", "activo"),
                    ("Almacen Don Pepe", "20234567894", "donpepe@almacen.com", "1123456789", "activo"),
                    ("Supermercado Central SA", "30998877665", "compras@central.com", "1198765432", "activo"),
                    ("Kiosco Las Flores", "27334455662", "lasflores@kiosco.com", "1133221100", "activo"),
                    ("Comercio El Faro (Inactivo)", "20112233445", "contacto@elfaro.com", "1188990011", "inactivo")
                ]
                cursor.executemany(
                    "INSERT INTO clientes (razon_social, cuit, email, telefono, estado) VALUES (?, ?, ?, ?, ?);",
                    clientes_iniciales
                )
                print("5 clientes iniciales cargados (incluye uno inactivo).")

            # Verificar si ya existen productos
            cursor.execute("SELECT COUNT(*) FROM productos;")
            cantidad_productos = cursor.fetchone()[0]

            if cantidad_productos == 0:
                productos_iniciales = [
                    ("Yerba Mate Especial 1kg", 3500.0, 50, 10),
                    ("Yerba Mate Suave 500g", 1800.0, 30, 10),
                    ("Yerba Mate Organica 500g", 2500.0, 4, 5),   # Stock bajo (< stock_minimo)
                    ("Aceite de Girasol 1.5L", 2800.0, 40, 10),
                    ("Aceite de Oliva Extra Virgen 500ml", 6200.0, 5, 5), # Stock en el minimo
                    ("Arroz Largo Fino 1kg", 1400.0, 100, 20),
                    ("Fideos Tallarines 500g", 1100.0, 80, 15),
                    ("Fideos Guiseros 500g", 1100.0, 60, 15),
                    ("Harina de Trigo 000 1kg", 950.0, 70, 15),
                    ("Cafe Tostado Molido 250g", 4200.0, 3, 5)     # Stock bajo
                ]
                cursor.executemany(
                    "INSERT INTO productos (nombre, precio, stock, stock_minimo) VALUES (?, ?, ?, ?);",
                    productos_iniciales
                )
                print("10 productos iniciales cargados (algunos con nombres similares y stock bajo).")

            conn.commit()
    except sqlite3.Error as e:
        print(f"Error al cargar datos iniciales: {e}")
        raise
