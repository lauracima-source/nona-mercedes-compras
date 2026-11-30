"""Datos inventados para probar el sistema."""


def cargar_datos_ejemplo(sistema):
    # código, nombre, unidad, último costo, stock
    sistema.alta_articulo("HAR01", "Harina 000", "kg", 900, 50)
    sistema.alta_articulo("LEV01", "Levadura", "kg", 4000, 2)
    sistema.alta_articulo("AZU01", "Azúcar", "kg", 1200, 20)
    sistema.alta_articulo("MAN01", "Manteca", "kg", 6000, 5)
    sistema.alta_articulo("DDL01", "Dulce de leche", "kg", 3500, 8)
    # razón social, CUIT, teléfono
    sistema.alta_proveedor("Molino San Martín", "30712345678", "351 555-0101")
    sistema.alta_proveedor("Distribuidora El Trigal", "30798765432", "351 555-0202")
    sistema.alta_proveedor("Lácteos La Vaquita", "30711122233", "351 555-0303")
    sistema.baja_proveedor("30711122233")
    return sistema
