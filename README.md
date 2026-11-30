# La Nona Mercedes - Compras

Trabajo final de Programación II: aplicación de consola en Python para las compras a proveedores de *La Nona Mercedes – Panadería y Kiosco*.

Está basada en el diagrama de clases y de casos de uso del proyecto de Modelado de Sistemas de Cima, Conejeros y Boscatto.

## Estructura

```
.
├── nona_compras/
│   ├── __init__.py
│   ├── models.py         # las clases: Proveedor, Articulo, DetalleCompra y Compra
│   ├── sistema.py        # los 4 casos de uso
│   ├── ordenamiento.py   # ordenamiento por selección
│   └── datos_ejemplo.py  # artículos y proveedores inventados para probar
├── tests/
│   ├── test_clases.py
│   └── test_casos_de_uso.py
├── main.py               # el menú
├── pytest.ini
├── pyproject.toml
└── uv.lock
```

| Caso de uso | Opción del menú |
|---|---|
| CU11 Gestionar proveedores | 1 |
| CU08 Gestionar compra a proveedor | 2 |
| CU09 Registrar recepción de mercadería | 3 |
| CU10 Registrar pago a proveedor | 4 |

## Instalación

Hace falta tener uv instalado.

```bash
git clone <url-del-repo>
cd <carpeta-del-repo>
uv sync
```

## Correr el programa

```bash
uv run main.py
```

Al arrancar se cargan datos de ejemplo, así se puede probar sin cargar nada. Los datos no se guardan al cerrar.

## Tests

```bash
uv run pytest -v
```
