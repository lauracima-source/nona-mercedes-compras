"""Los 4 casos de uso: CU11 proveedores, CU08 compra, CU09 recepción y CU10 pago."""
from nona_compras.models import Articulo, Compra, Proveedor
from nona_compras.ordenamiento import ordenar_por_seleccion

CRITERIOS_COMPRAS = {
    "numero": lambda c: c.numero,
    "total": lambda c: c.calcular_total(),
    "proveedor": lambda c: c.proveedor.razon_social.lower(),
}


class SistemaCompras:
    def __init__(self):
        self.proveedores = {}  # por CUIT
        self.articulos = {}  # por código
        self.compras = []

    # CU11 Gestionar proveedores
    def alta_proveedor(self, razon_social, cuit, telefono=""):
        proveedor = Proveedor(razon_social, cuit, telefono)
        if proveedor.cuit in self.proveedores:
            raise ValueError(f"Ya existe un proveedor con CUIT {proveedor.cuit}")
        self.proveedores[proveedor.cuit] = proveedor
        return proveedor

    def baja_proveedor(self, cuit):
        self.buscar_proveedor(cuit).dar_baja()

    def buscar_proveedor(self, cuit):
        cuit = cuit.replace("-", "").strip()
        if cuit not in self.proveedores:
            raise ValueError(f"No existe un proveedor con CUIT {cuit}")
        return self.proveedores[cuit]

    def existe_proveedor(self, cuit):
        return cuit.replace("-", "").strip() in self.proveedores

    def listar_proveedores(self):
        return ordenar_por_seleccion(self.proveedores.values(), lambda p: p.razon_social.lower())

    # CU08 Gestionar compra a proveedor
    def iniciar_compra(self, cuit):
        compra = Compra(len(self.compras) + 1, self.buscar_proveedor(cuit))
        self.compras.append(compra)
        return compra

    def agregar_item(self, compra, codigo, cantidad, costo):
        compra.agregar_articulo(self.buscar_articulo(codigo), cantidad, costo)

    def confirmar_compra(self, compra):
        compra.confirmar()

    def descartar_compra(self, compra):
        compra.descartar()

    # CU09 Registrar recepción de mercadería
    def compras_pendientes_de_recepcion(self):
        return [c for c in self.compras if c.estado == "Pendiente de recepción"]

    def registrar_recepcion(self, compra, remito, recibidas):
        return compra.registrar_recepcion(remito, recibidas)

    # CU10 Registrar pago a proveedor
    def compras_pendientes_de_pago(self):
        return [c for c in self.compras if c.estado in ("Recibida", "Pago a conciliar")]

    def registrar_pago(self, compra, medio_pago, importe):
        compra.registrar_pago(medio_pago, importe)

    def registrar_conformidad(self, compra, recibo):
        compra.registrar_conformidad(recibo)

    # Listado ordenado de compras
    def listar_compras(self, criterio="numero"):
        hechas = [c for c in self.compras if c.estado not in ("En carga", "Descartada")]
        return ordenar_por_seleccion(hechas, CRITERIOS_COMPRAS[criterio])

    # Artículos
    def alta_articulo(self, codigo, nombre, unidad, ultimo_costo, stock=0):
        articulo = Articulo(codigo, nombre, unidad, ultimo_costo, stock)
        if articulo.codigo in self.articulos:
            raise ValueError(f"Ya existe un artículo con código {articulo.codigo}")
        self.articulos[articulo.codigo] = articulo
        return articulo

    def buscar_articulo(self, codigo):
        codigo = codigo.strip().upper()
        if codigo not in self.articulos:
            raise ValueError(f"No existe el artículo {codigo}")
        return self.articulos[codigo]

    def buscar_compra(self, numero, entre):
        for compra in entre:
            if compra.numero == numero:
                return compra
        raise ValueError(f"No hay una compra {numero} en la lista")
