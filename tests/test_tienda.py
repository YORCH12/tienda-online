import pytest

from carrito import Cart, Coupon
from catalogo import Catalog, Product
from pedidos import checkout, shipping_cost


def make_catalog() -> Catalog:
    return Catalog(
        [
            Product("A", "Libro", 15_000, 3),
            Product("B", "Pluma", 5_000, 2),
        ]
    )


def test_rechaza_cantidad_cero() -> None:
    catalog = make_catalog()
    cart = Cart()

    with pytest.raises(ValueError, match="entero mayor que cero"):
        cart.add_product(catalog, "A", 0)


def test_rechaza_cantidad_mayor_a_existencias() -> None:
    catalog = make_catalog()
    cart = Cart()

    with pytest.raises(ValueError, match="existencias suficientes"):
        cart.add_product(catalog, "A", 4)
    assert cart.quantities() == {}


def test_cantidad_acumulada_no_supera_existencias() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 2)

    with pytest.raises(ValueError, match="existencias suficientes"):
        cart.add_product(catalog, "A", 2)
    assert cart.quantities() == {"A": 2}


def test_rechaza_cupon_inactivo() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)

    with pytest.raises(ValueError, match="no está activo"):
        cart.discount(catalog, Coupon("PAUSA", 10, 0, active=False))


def test_rechaza_cupon_si_no_se_alcanza_minimo() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "B", 1)

    with pytest.raises(ValueError, match="compra mínima"):
        cart.discount(catalog, Coupon("MINIMO", 10, 10_000))


def test_calcula_descuento_porcentual() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)

    assert cart.discount(catalog, Coupon("DIEZ", 20, 15_000)) == 3_000


def test_envio_gratis_desde_el_umbral() -> None:
    assert shipping_cost(49_999) == 9_900
    assert shipping_cost(50_000) == 0


def test_no_confirma_carrito_vacio() -> None:
    with pytest.raises(ValueError, match="carrito vacío"):
        checkout(Cart(), make_catalog(), "P-0001")


@pytest.mark.parametrize("order_number", ["", "   ", "\t\n"])
def test_rechaza_numero_pedido_vacio_o_con_espacios(order_number: str) -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)

    with pytest.raises(ValueError, match="número de pedido"):
        checkout(cart, catalog, order_number)

    assert cart.quantities() == {"A": 1}


def test_existencias_se_validan_antes_de_cualquier_descuento(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)
    cart.add_product(catalog, "B", 1)
    catalog.get_product("B").stock = 0

    def fail_if_discount_is_calculated(*args: object, **kwargs: object) -> int:
        raise AssertionError("No debe calcularse el descuento si falta inventario.")

    monkeypatch.setattr(cart, "discount", fail_if_discount_is_calculated)

    with pytest.raises(ValueError, match="Existencias insuficientes"):
        checkout(cart, catalog, "P-0001", Coupon("AHORRO", 10, 0))

    assert catalog.get_product("A").stock == 3
    assert catalog.get_product("B").stock == 0
    assert cart.quantities() == {"A": 1, "B": 1}


def test_confirma_pedido_y_descuenta_inventario() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 2)
    coupon = Coupon("AHORRO", 10, 30_000)

    order = checkout(cart, catalog, "P-0002", coupon)

    assert order.subtotal_cents == 30_000
    assert order.discount_cents == 3_000
    assert order.shipping_cents == 9_900
    assert order.total_cents == 36_900
    assert catalog.get_product("A").stock == 1
    assert cart.quantities() == {}
