import pytest

from carrito import Cart, Coupon
from catalogo import Catalog, Product, availability_status, crear_catalogo_inicial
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


def test_no_agrega_producto_agotado() -> None:
    catalog = Catalog([Product("A", "Libro", 15_000, 0)])
    cart = Cart()

    with pytest.raises(ValueError, match="existencias suficientes"):
        cart.add_product(catalog, "A", 1)

    assert cart.quantities() == {}


def test_cantidad_acumulada_no_supera_existencias() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 2)

    with pytest.raises(ValueError, match="existencias suficientes"):
        cart.add_product(catalog, "A", 2)
    assert cart.quantities() == {"A": 2}


def test_no_supera_diez_unidades_acumuladas() -> None:
    catalog = Catalog([Product("A", "Libro", 1_000, 20)])
    cart = Cart()
    cart.add_product(catalog, "A", 6)
    cart.add_product(catalog, "A", 4)

    with pytest.raises(ValueError, match="más de 10 unidades"):
        cart.add_product(catalog, "A", 1)

    assert cart.quantities() == {"A": 10}


@pytest.mark.parametrize("quantity", [0, -1, 1.5, 4, 11])
def test_cambiar_cantidad_aplica_las_mismas_validaciones(quantity: int) -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)

    with pytest.raises(ValueError):
        cart.set_quantity(catalog, "A", quantity)

    assert cart.quantities() == {"A": 1}


def test_cambiar_cantidad_valida_y_quitar_producto() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)
    assert catalog.get_product("A").stock == 3

    cart.set_quantity(catalog, "A", 3)
    assert cart.quantities() == {"A": 3}
    assert catalog.get_product("A").stock == 3

    cart.remove_product("A")
    assert cart.quantities() == {}
    assert catalog.get_product("A").stock == 3


def test_estado_de_disponibilidad_por_existencias() -> None:
    assert availability_status(0) == "Agotado"
    assert availability_status(5) == "Últimas piezas"
    assert availability_status(6) == "Disponible"


def test_catalogo_inicial_contiene_doce_productos() -> None:
    assert len(crear_catalogo_inicial().products()) == 12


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
        checkout(Cart(), make_catalog())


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
        checkout(cart, catalog, Coupon("AHORRO", 10, 0))

    assert catalog.get_product("A").stock == 3
    assert catalog.get_product("B").stock == 0
    assert cart.quantities() == {"A": 1, "B": 1}


def test_fallo_de_cupon_conserva_carrito_y_existencias() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 1)

    with pytest.raises(ValueError, match="compra mínima"):
        checkout(cart, catalog, Coupon("MINIMO", 10, 15_001))

    assert catalog.get_product("A").stock == 3
    assert cart.quantities() == {"A": 1}


def test_confirma_pedido_y_descuenta_inventario() -> None:
    catalog = make_catalog()
    cart = Cart()
    cart.add_product(catalog, "A", 2)
    coupon = Coupon("AHORRO", 10, 30_000)

    assert catalog.get_product("A").stock == 3
    order = checkout(cart, catalog, coupon)

    assert order.subtotal_cents == 30_000
    assert order.discount_cents == 3_000
    assert order.shipping_cents == 9_900
    assert order.total_cents == 36_900
    assert catalog.get_product("A").stock == 1
    assert cart.quantities() == {}


def test_pedido_genera_numeros_unicos() -> None:
    catalog = make_catalog()
    first_cart = Cart()
    first_cart.add_product(catalog, "A", 1)
    second_cart = Cart()
    second_cart.add_product(catalog, "A", 1)

    first_order = checkout(first_cart, catalog)
    second_order = checkout(second_cart, catalog)

    assert first_order.order_number.startswith("PED-")
    assert second_order.order_number.startswith("PED-")
    assert first_order.order_number != second_order.order_number
