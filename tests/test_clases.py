"""Al menos un test por clase."""
import pytest
from nona_compras.models import Articulo, Compra, DetalleCompra, Proveedor
from nona_compras.ordenamiento import ordenar_por_seleccion


def test_proveedor_valida_el_cuit():
    proveedor = Proveedor("Molino", "30-71234567-8")  # Arrange y Act
    assert proveedor.cuit == "30712345678"  # Assert: se guarda sin guiones
    with pytest.raises(ValueError):
        Proveedor("Molino", "123")
    with pytest.raises(TypeError):
        Proveedor("Molino", 30712345678)


def test_articulo_suma_stock_y_no_queda_negativo():
    articulo = Articulo("HAR01", "Harina", "kg", 900, 10)
    articulo.actualizar_stock(5)
    assert articulo.stock == 15
    with pytest.raises(ValueError):
        articulo.actualizar_stock(-20)


def test_detalle_compra_calcula_con_lo_recibido():
    detalle = DetalleCompra(Articulo("HAR01", "Harina", "kg", 900), 10, 1000)
    assert detalle.calcular_subtotal() == 10000  # todavía con lo pedido
    detalle.cantidad_recibida = 8
    assert detalle.calcular_subtotal() == 8000  # ahora con lo que llegó


def test_compra_suma_stock_recien_al_recibir():
    harina = Articulo("HAR01", "Harina", "kg", 900, 10)
    compra = Compra(1, Proveedor("Molino", "30712345678"))
    compra.agregar_articulo(harina, 20, 900)
    compra.confirmar()
    assert harina.stock == 10  # pedir no cambia el stock
    compra.registrar_recepcion("R-001", [20])
    assert harina.stock == 30 and compra.estado == "Recibida"


def test_no_se_compra_a_un_proveedor_dado_de_baja():
    proveedor = Proveedor("Molino", "30712345678")
    proveedor.dar_baja()
    with pytest.raises(ValueError):
        Compra(1, proveedor)


def test_ordenamiento_por_seleccion():
    assert ordenar_por_seleccion([5, 2, 4, 1], lambda x: x) == [1, 2, 4, 5]
    assert ordenar_por_seleccion([], lambda x: x) == []
