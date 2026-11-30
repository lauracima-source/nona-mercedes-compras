"""Al menos un test por caso de uso."""
import pytest
from nona_compras.datos_ejemplo import cargar_datos_ejemplo
from nona_compras.sistema import SistemaCompras

MOLINO = "30712345678"
TRIGAL = "30798765432"
VAQUITA = "30711122233"  # dado de baja


@pytest.fixture()
def sistema():
    """Un sistema nuevo para cada test."""
    return cargar_datos_ejemplo(SistemaCompras())


def compra_recibida(sistema):
    compra = sistema.iniciar_compra(MOLINO)
    sistema.agregar_item(compra, "HAR01", 20, 1000)
    sistema.confirmar_compra(compra)
    sistema.registrar_recepcion(compra, "R-001", [20])
    return compra


# CU11 Gestionar proveedores
def test_cu11_alta_y_cuit_repetido(sistema):
    sistema.alta_proveedor("Huevos Don Pedro", "20-33444555-6")
    assert sistema.buscar_proveedor("20334445556").razon_social == "Huevos Don Pedro"
    with pytest.raises(ValueError):
        sistema.alta_proveedor("Otro", MOLINO)


def test_cu11_listado_ordenado_por_razon_social(sistema):
    nombres = [p.razon_social for p in sistema.listar_proveedores()]
    assert nombres == ["Distribuidora El Trigal", "Lácteos La Vaquita", "Molino San Martín"]


# CU08 Gestionar compra a proveedor
def test_cu08_compra_queda_pendiente_y_no_cambia_stock(sistema):
    compra = sistema.iniciar_compra(TRIGAL)
    sistema.agregar_item(compra, "AZU01", 10, 1200)
    sistema.agregar_item(compra, "DDL01", 4, 3600)
    sistema.confirmar_compra(compra)
    assert compra.estado == "Pendiente de recepción" and compra.calcular_total() == 26400
    assert sistema.articulos["AZU01"].stock == 20


def test_cu08_no_se_compra_a_un_proveedor_dado_de_baja(sistema):
    with pytest.raises(ValueError):
        sistema.iniciar_compra(VAQUITA)


def test_cu08_compra_sin_articulos_no_se_confirma(sistema):
    compra = sistema.iniciar_compra(MOLINO)
    with pytest.raises(ValueError):
        sistema.confirmar_compra(compra)


# CU09 Registrar recepción de mercadería
def test_cu09_llego_menos_de_lo_pedido(sistema):
    compra = sistema.iniciar_compra(MOLINO)
    sistema.agregar_item(compra, "HAR01", 20, 1000)
    sistema.confirmar_compra(compra)
    cambiaron = sistema.registrar_recepcion(compra, "R-001", [15])
    assert sistema.articulos["HAR01"].stock == 65  # 50 + 15
    assert compra.calcular_total() == 15000  # se paga lo que llegó
    assert [a.codigo for a in cambiaron] == ["HAR01"]  # el costo pasó de 900 a 1000


def test_cu09_no_se_recibe_mas_de_lo_pedido(sistema):
    compra = sistema.iniciar_compra(MOLINO)
    sistema.agregar_item(compra, "HAR01", 20, 900)
    sistema.confirmar_compra(compra)
    with pytest.raises(ValueError):
        sistema.registrar_recepcion(compra, "R-001", [25])
    assert sistema.articulos["HAR01"].stock == 50  # no cambió nada


# CU10 Registrar pago a proveedor
def test_cu10_pago_y_conformidad(sistema):
    compra = compra_recibida(sistema)
    sistema.registrar_pago(compra, "transferencia", 20000)
    assert compra.estado == "Pago a conciliar"
    sistema.registrar_conformidad(compra, "REC-77")
    assert compra.estado == "Pagada"


def test_cu10_el_importe_tiene_que_ser_el_total(sistema):
    compra = compra_recibida(sistema)
    with pytest.raises(ValueError):
        sistema.registrar_pago(compra, "efectivo", 5000)


# Listado ordenado
def test_compras_ordenadas_por_total(sistema):
    for cuit, codigo, cantidad in [(MOLINO, "HAR01", 30), (TRIGAL, "AZU01", 5), (MOLINO, "LEV01", 2)]:
        compra = sistema.iniciar_compra(cuit)
        sistema.agregar_item(compra, codigo, cantidad, 1000)
        sistema.confirmar_compra(compra)
    assert [c.calcular_total() for c in sistema.listar_compras("total")] == [2000, 5000, 30000]
