"""Menú de compras de La Nona Mercedes: una opción por caso de uso. Se corre con: uv run main.py"""
from nona_compras.datos_ejemplo import cargar_datos_ejemplo
from nona_compras.models import MEDIOS_DE_PAGO
from nona_compras.sistema import SistemaCompras


def pedir_entero(mensaje):
    """Pregunta hasta que se escriba un número entero."""
    while True:
        try:
            return int(input(mensaje))
        except ValueError:
            print("  Escribí un número entero.")


def pedir_opcion(mensaje, opciones):
    """Pregunta hasta que la respuesta sea una de las opciones."""
    while True:
        validas = "/".join(opciones)
        respuesta = input(f"{mensaje} ({validas}): ").strip().lower()
        if respuesta in opciones:
            return respuesta
        print("  Opción inválida.")


def alta_proveedor(sistema, cuit=None):
    razon_social = input("Razón social: ")
    if cuit is None:
        cuit = input("CUIT (11 números): ")
    telefono = input("Teléfono: ")
    proveedor = sistema.alta_proveedor(razon_social, cuit, telefono)
    print("  ✔ Proveedor registrado:", proveedor)
    return proveedor


# CU11 Gestionar proveedores
def menu_proveedores(sistema):
    print("\n--- CU11 Gestionar proveedores ---")
    print("1. Listar   2. Dar de alta   3. Dar de baja")
    opcion = input("Opción: ")
    if opcion == "1":
        for proveedor in sistema.listar_proveedores():
            print(" ", proveedor)
    elif opcion == "2":
        alta_proveedor(sistema)
    elif opcion == "3":
        sistema.baja_proveedor(input("CUIT: "))
        print("  ✔ Dado de baja.")


# CU08 Gestionar compra a proveedor
def menu_compra(sistema):
    print("\n--- CU08 Nueva compra a proveedor ---")
    cuit = input("CUIT del proveedor: ").strip()
    if not sistema.existe_proveedor(cuit):
        # extend de CU11: si no está registrado, se da de alta y se sigue con la compra
        if pedir_opcion("Ese proveedor no está registrado. ¿Darlo de alta?", ("s", "n")) == "n":
            return
        alta_proveedor(sistema, cuit)
    compra = sistema.iniciar_compra(cuit)
    print(f"Compra N° {compra.numero} a {compra.proveedor.razon_social}")
    while True:
        codigo = input("Código del artículo (Enter para terminar): ").strip()
        if not codigo:
            break
        try:
            articulo = sistema.buscar_articulo(codigo)
            print(f"  Hay {articulo.stock} {articulo.unidad}. Último costo: ${articulo.ultimo_costo}")
            cantidad = pedir_entero("Cantidad: ")
            costo = pedir_entero("Costo unitario: $")
            sistema.agregar_item(compra, codigo, cantidad, costo)
        except ValueError as error:
            print("  ✘", error)
        print(f"  Total: ${compra.calcular_total()}")
    if not compra.detalles or pedir_opcion("¿Confirmar la compra?", ("s", "n")) == "n":
        sistema.descartar_compra(compra)
        print("  Compra descartada.")
        return
    sistema.confirmar_compra(compra)
    print("  ✔", compra)


# CU09 Registrar recepción de mercadería
def menu_recepcion(sistema):
    print("\n--- CU09 Registrar recepción de mercadería ---")
    pendientes = sistema.compras_pendientes_de_recepcion()
    if not pendientes:
        print("  No hay compras pendientes de recepción.")
        return
    for compra in pendientes:
        print(" ", compra)
    compra = sistema.buscar_compra(pedir_entero("N° de compra: "), pendientes)
    remito = input("N° de remito del proveedor: ").strip()
    recibidas = []
    for detalle in compra.detalles:
        pregunta = f"{detalle.articulo.nombre} (pedido {detalle.cantidad_pedida}), recibido: "
        recibidas.append(pedir_entero(pregunta))
    cambiaron = sistema.registrar_recepcion(compra, remito, recibidas)
    print("  ✔", compra)
    for articulo in cambiaron:
        print(f"  Aviso: cambió el costo de {articulo.nombre}, revisar su precio de venta.")


# CU10 Registrar pago a proveedor
def menu_pago(sistema):
    print("\n--- CU10 Registrar pago a proveedor ---")
    pendientes = sistema.compras_pendientes_de_pago()
    if not pendientes:
        print("  No hay compras para pagar.")
        return
    for compra in pendientes:
        print(" ", compra)
    compra = sistema.buscar_compra(pedir_entero("N° de compra: "), pendientes)
    if compra.estado == "Recibida":
        medio = pedir_opcion("Medio de pago", MEDIOS_DE_PAGO)
        importe = pedir_entero(f"Importe (total ${compra.calcular_total()}): $")
        sistema.registrar_pago(compra, medio, importe)
    else:
        sistema.registrar_conformidad(compra, input("N° de recibo del proveedor: ").strip())
    print("  ✔", compra)


def menu_listado(sistema):
    print("\n--- Compras ordenadas ---")
    criterio = pedir_opcion("Ordenar por", ("numero", "total", "proveedor"))
    for compra in sistema.listar_compras(criterio):
        print(" ", compra)


# Menú principal
def main():
    sistema = cargar_datos_ejemplo(SistemaCompras())
    opciones = {"1": menu_proveedores, "2": menu_compra, "3": menu_recepcion,
                "4": menu_pago, "5": menu_listado}
    while True:
        print("\n===== LA NONA MERCEDES - COMPRAS =====")
        print("1. Gestionar proveedores (CU11)")
        print("2. Nueva compra a proveedor (CU08)")
        print("3. Registrar recepción de mercadería (CU09)")
        print("4. Registrar pago a proveedor (CU10)")
        print("5. Ver compras ordenadas")
        print("0. Salir")
        opcion = input("Opción: ").strip()
        if opcion == "0":
            break
        if opcion in opciones:
            try:
                opciones[opcion](sistema)
            except ValueError as error:  # muestro el error y sigo
                print("  ✘", error)


if __name__ == "__main__":
    main()
