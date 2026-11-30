"""Clases del diagrama de clases de La Nona Mercedes que usa el flujo de compras."""

MEDIOS_DE_PAGO = ("efectivo", "transferencia")


class Proveedor:
    def __init__(self, razon_social: str, cuit: str, telefono: str = ""):
        if not razon_social:
            raise ValueError("La razón social es obligatoria")
        self.razon_social = razon_social
        self.cuit = cuit  # pasa por el setter y se valida
        self.telefono = telefono
        self.activo = True  # en vez de borrarlo, se da de baja
        # un proveedor abastece muchas compras (1 a muchos)
        self.compras = []

    # cuit con getter y setter
    @property
    def cuit(self):
        return self.__cuit

    @cuit.setter
    def cuit(self, valor):
        if not isinstance(valor, str):
            raise TypeError("El CUIT tiene que ser un texto")
        valor = valor.replace("-", "").strip()
        if len(valor) != 11 or not valor.isdigit():
            raise ValueError("El CUIT tiene que tener 11 números")
        self.__cuit = valor

    def dar_baja(self):
        self.activo = False

    def __str__(self):
        estado = "" if self.activo else " (dado de baja)"
        return f"{self.razon_social} - CUIT {self.cuit} - {len(self.compras)} compras{estado}"


class Articulo:
    def __init__(self, codigo: str, nombre: str, unidad: str, ultimo_costo: int, stock: int = 0):
        if not codigo or not nombre:
            raise ValueError("El código y el nombre son obligatorios")
        if ultimo_costo <= 0:
            raise ValueError("El costo tiene que ser mayor a cero")
        if stock < 0:
            raise ValueError("El stock no puede ser negativo")
        self.codigo = codigo.strip().upper()
        self.nombre = nombre
        self.unidad = unidad  # kg, litro, unidad...
        self.ultimo_costo = ultimo_costo
        # privado, solo cambia con actualizar_stock()
        self.__stock = stock

    # stock: se puede leer pero no asignar
    @property
    def stock(self):
        return self.__stock

    def actualizar_stock(self, cantidad: int):
        """Suma o resta stock. Nunca queda negativo."""
        if self.__stock + cantidad < 0:
            raise ValueError(f"Stock insuficiente de {self.nombre}: hay {self.__stock}")
        self.__stock += cantidad

    def __str__(self):
        stock = f"{self.stock} {self.unidad}"
        return f"{self.codigo} - {self.nombre} - stock: {stock} - último costo ${self.ultimo_costo}"


# Clase asociación entre Compra y Articulo: un renglón del pedido
class DetalleCompra:
    def __init__(self, articulo, cantidad_pedida: int, costo_unitario: int):
        if cantidad_pedida <= 0 or costo_unitario <= 0:
            raise ValueError("La cantidad y el costo tienen que ser mayores a cero")
        self.articulo = articulo
        self.cantidad_pedida = cantidad_pedida
        self.costo_unitario = costo_unitario
        self.cantidad_recibida = None  # se carga al recibir la mercadería

    def calcular_subtotal(self) -> int:
        # antes de recibir se calcula con lo pedido; después, con lo que llegó
        if self.cantidad_recibida is None:
            return self.cantidad_pedida * self.costo_unitario
        return self.cantidad_recibida * self.costo_unitario

    def __str__(self):
        texto = f"{self.articulo.nombre}: pedido {self.cantidad_pedida} a ${self.costo_unitario}"
        if self.cantidad_recibida is not None:
            texto += f", recibido {self.cantidad_recibida}"
        return texto


class Compra:
    def __init__(self, numero: int, proveedor):
        if not proveedor.activo:
            raise ValueError(f"{proveedor.razon_social} está dado de baja")
        self.numero = numero
        self.proveedor = proveedor
        # En carga -> Pendiente de recepción -> Recibida -> Pago a conciliar -> Pagada
        self.estado = "En carga"
        self.detalles = []  # los renglones del pedido
        self.remito = None
        self.medio_pago = None
        self.recibo_proveedor = None

    def agregar_articulo(self, articulo, cantidad: int, costo: int):
        if self.estado != "En carga":
            raise ValueError("La compra ya no se puede modificar")
        if articulo in [d.articulo for d in self.detalles]:
            raise ValueError(f"{articulo.nombre} ya está en la compra")
        self.detalles.append(DetalleCompra(articulo, cantidad, costo))

    def calcular_total(self) -> int:
        return sum(d.calcular_subtotal() for d in self.detalles)

    def confirmar(self):
        if self.estado != "En carga":
            raise ValueError("La compra ya no se puede modificar")
        if not self.detalles:
            raise ValueError("La compra no tiene artículos")
        self.estado = "Pendiente de recepción"
        self.proveedor.compras.append(self)

    def descartar(self):
        if self.estado != "En carga":
            raise ValueError("Solo se puede descartar una compra en carga")
        self.estado = "Descartada"

    def registrar_recepcion(self, remito: str, recibidas: list) -> list:
        """Carga lo que llegó, suma el stock y devuelve los artículos que cambiaron de costo."""
        if self.estado != "Pendiente de recepción":
            raise ValueError("La compra no está pendiente de recepción")
        if not remito:
            raise ValueError("Falta el número de remito")
        if len(recibidas) != len(self.detalles):
            raise ValueError("Falta la cantidad recibida de algún artículo")
        # primero controlo todo, después cambio
        for detalle, cantidad in zip(self.detalles, recibidas):
            if cantidad < 0 or cantidad > detalle.cantidad_pedida:
                raise ValueError(f"Cantidad inválida para {detalle.articulo.nombre}")
        cambiaron = []
        for detalle, cantidad in zip(self.detalles, recibidas):
            detalle.cantidad_recibida = cantidad
            detalle.articulo.actualizar_stock(cantidad)
            if detalle.costo_unitario != detalle.articulo.ultimo_costo:
                cambiaron.append(detalle.articulo)
                detalle.articulo.ultimo_costo = detalle.costo_unitario
        self.remito = remito
        self.estado = "Recibida"
        return cambiaron

    def registrar_pago(self, medio_pago: str, importe: int):
        if self.estado != "Recibida":
            raise ValueError("Solo se paga una compra recibida y sin pagar")
        if medio_pago not in MEDIOS_DE_PAGO:
            raise ValueError(f"Medio de pago inválido: {MEDIOS_DE_PAGO}")
        if importe != self.calcular_total():
            raise ValueError(f"El importe tiene que ser el total recibido: ${self.calcular_total()}")
        self.medio_pago = medio_pago
        self.estado = "Pago a conciliar"

    def registrar_conformidad(self, recibo: str):
        if self.estado != "Pago a conciliar":
            raise ValueError("La compra no tiene un pago para conciliar")
        if not recibo:
            raise ValueError("Falta el número de recibo del proveedor")
        self.recibo_proveedor = recibo
        self.estado = "Pagada"

    def __str__(self):
        total = self.calcular_total()
        return f"Compra {self.numero} [{self.estado}] - {self.proveedor.razon_social} - total ${total}"
